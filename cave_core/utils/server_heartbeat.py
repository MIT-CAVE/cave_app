"""
Per-server heartbeat and interrupted-session recovery utilities.

Each server process publishes a single TTL-backed liveness key
(`server:{SERVER_ID}:alive`) and records `SERVER_ID` in `session:{id}:executing`
while running an API command. If a server crashes or reloads mid-command,
reconnecting or switching users automatically detect the dead owner (immediately
or via a deduplicated on-demand watchdog once the TTL expires), clear the stale
lock, and broadcast the prior session state.
"""

# Framework Imports
from django.apps import apps
from django.conf import settings
from django.db import connections

# External Imports
import atexit
import threading
import uuid

# Internal Imports
from cave_core.models.cache import cache
from cave_core.websockets.cave_ws_broadcaster import CaveWSBroadcaster

# Unique identifier for this server process
SERVER_ID = uuid.uuid4().hex

# Heartbeat timing constants (seconds)
HEARTBEAT_INTERVAL = 5
HEARTBEAT_TTL = 15
RECOVERY_LOCK_TTL = 30
DEV_ACTIVE_SERVER_KEY = "server:dev:active_id"

_heartbeat_lock = threading.Lock()
_heartbeat_started = False
_stop_event = threading.Event()

_watchers_lock = threading.Lock()
_active_watchers: set[tuple[int, str]] = set()


def server_alive_key(server_id: str) -> str:
    return f"server:{server_id}:alive"


def session_executing_key(session_id: int) -> str:
    return f"session:{session_id}:executing"


def session_recovery_key(session_id: int, owner_id: str) -> str:
    return f"session:{session_id}:recovering:{owner_id}"


def _heartbeat_loop() -> None:
    while not _stop_event.wait(HEARTBEAT_INTERVAL):
        try:
            if not settings.PRODUCTION_MODE:
                prev_server_id = cache.get(DEV_ACTIVE_SERVER_KEY)
                if prev_server_id and prev_server_id != SERVER_ID:
                    cache.delete(server_alive_key(prev_server_id))
                    print(f"Heartbeat: Replaced stale dev server {prev_server_id} with {SERVER_ID}")
                cache.set(DEV_ACTIVE_SERVER_KEY, SERVER_ID, timeout=None)
            cache.set(server_alive_key(SERVER_ID), True, timeout=HEARTBEAT_TTL)
        except Exception:
            pass


def start_heartbeat() -> None:
    """
    Start the per-process heartbeat daemon thread (idempotent).
    Writes `server:{SERVER_ID}:alive` immediately so lock ownership is valid right away.
    """
    global _heartbeat_started
    with _heartbeat_lock:
        if _heartbeat_started:
            return
        _stop_event.clear()
        try:
            if not settings.PRODUCTION_MODE:
                prev_server_id = cache.get(DEV_ACTIVE_SERVER_KEY)
                if prev_server_id and prev_server_id != SERVER_ID:
                    cache.delete(server_alive_key(prev_server_id))
                cache.set(DEV_ACTIVE_SERVER_KEY, SERVER_ID, timeout=None)
            cache.set(server_alive_key(SERVER_ID), True, timeout=HEARTBEAT_TTL)
        except Exception:
            pass
        thread = threading.Thread(
            target=_heartbeat_loop,
            name=f"cave-heartbeat-{SERVER_ID[:8]}",
            daemon=True,
        )
        thread.start()
        atexit.register(stop_heartbeat)
        _heartbeat_started = True


def stop_heartbeat() -> None:
    """
    Stop the heartbeat thread and immediately remove this server's alive key on graceful shutdown.
    """
    global _heartbeat_started
    with _heartbeat_lock:
        _stop_event.set()
        _heartbeat_started = False
    try:
        cache.delete(server_alive_key(SERVER_ID))
    except Exception:
        pass


def is_server_alive(server_id) -> bool:
    """
    Check whether the server that owns a session lock is still alive.
    """
    if server_id == SERVER_ID:
        return True
    if isinstance(server_id, str):
        return bool(cache.get(server_alive_key(server_id), False))
    # Legacy boolean `True` (no server_id recorded)
    return bool(server_id)


def recover_interrupted_session(
    session_id: int,
    owner_id: str,
    broadcast_overwrite: bool = True,
) -> bool:
    """
    Atomically recover a session whose owning server died while executing.
    Clears the executing lock, notifies users, and optionally broadcasts the reverted state.
    Returns True if this call performed recovery, False if another worker already did.
    """
    if not cache.add(session_recovery_key(session_id, owner_id), True, timeout=RECOVERY_LOCK_TTL):
        return False

    current_owner = cache.get(session_executing_key(session_id), False)
    if current_owner != owner_id:
        return False

    cache.set(session_executing_key(session_id), False)

    Sessions = apps.get_model("cave_core", "Sessions")
    session = Sessions.objects.filter(id=session_id).first()
    if session is not None:
        if broadcast_overwrite:
            session.broadcast_changed_data(
                previous_versions={},
                broadcast_loading=False,
                force_overwrite=True,
            )
            session.broadcast_loading(False)
        CaveWSBroadcaster(session).notify(
            title="Session Restored:",
            message="The previous operation was interrupted by a server crash or restart. Your session has been restored to its prior state.",
            theme="warning",
            duration=10,
        )
    return True


def _watch_session(session_id: int, owner_id: str) -> None:
    try:
        while not _stop_event.is_set():
            if _stop_event.wait(HEARTBEAT_INTERVAL):
                return
            current_owner = cache.get(session_executing_key(session_id), False)
            if current_owner != owner_id:
                return
            if not is_server_alive(owner_id):
                recover_interrupted_session(session_id, owner_id, broadcast_overwrite=True)
                return
    finally:
        with _watchers_lock:
            _active_watchers.discard((session_id, owner_id))
        connections.close_all()


def ensure_session_watchdog(session_id: int, owner_id: str) -> None:
    """
    Spawn a deduplicated background watcher for a session locked by another server.
    If that server's heartbeat expires before the lock clears, automatically recovers the session.
    """
    if not isinstance(owner_id, str) or owner_id == SERVER_ID:
        return
    key = (session_id, owner_id)
    with _watchers_lock:
        if key in _active_watchers:
            return
        _active_watchers.add(key)
    thread = threading.Thread(
        target=_watch_session,
        args=(session_id, owner_id),
        name=f"cave-watchdog-{session_id}-{owner_id[:8]}",
        daemon=True,
    )
    thread.start()


def check_or_recover_session(
    session_id: int,
    spawn_watchdog: bool = True,
    broadcast_overwrite_on_recover: bool = False,
) -> bool:
    """
    Check if a session is actively executing on a live server.
    - Returns False if unlocked (1 cache GET).
    - Returns True immediately if owned by this server (1 cache GET).
    - If owned by another server that is dead, recovers the session and returns False.
    - If owned by another server that is still alive, optionally spawns an on-demand
      watchdog to auto-recover if its heartbeat expires, and returns True.
    """
    owner_id = cache.get(session_executing_key(session_id), False)
    if not owner_id:
        return False
    if owner_id == SERVER_ID:
        return True
    if not is_server_alive(owner_id):
        recover_interrupted_session(
            session_id,
            owner_id,
            broadcast_overwrite=broadcast_overwrite_on_recover,
        )
        return False
    if spawn_watchdog and isinstance(owner_id, str):
        ensure_session_watchdog(session_id, owner_id)
    return True
