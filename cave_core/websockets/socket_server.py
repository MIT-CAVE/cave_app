from django.conf import settings
from django.db import connections
import threading

from cave_core.utils.server_heartbeat import check_or_recover_session
from .commands import get_command
from django_sockets.sockets import BaseSocketServer


class Request:
    """
    A simple request object class to mimic the behavior of the request object passed by DRF
    """

    def __init__(self, user, data):
        self.data = data
        self.user = user


class SocketServer(BaseSocketServer):
    def configure(self):
        self.hosts = settings.DJANGO_SOCKET_HOSTS

    def receive(self, data):
        data_data = data.get("data")
        if settings.DEBUG:
            print(
                f"WS RECEIVE command='{data.get('command')}', api_command='{data_data.get('api_command')}'"
            )
        request = Request(self.scope.get("user"), data_data)
        command = get_command(data.get("command"))
        command(request)

    def connect(self):
        user = self.scope.get("user")
        if (
            not user
            or getattr(user, "is_anonymous", True)
            or not getattr(user, "is_authenticated", False)
        ):
            print("SOCKET CONNECTION REJECTED: AnonymousUser")
            self.send(
                {
                    "event": "auth_status",
                    "authenticated": False,
                    "redirect": "/cave/auth/login/",
                }
            )
            # self.close(code=4401)
            return

        self.channel_id = str(user.id)
        self.subscribe(self.channel_id)
        print(f"SOCKET CONNECTION OPENED")
        if user.session_id is not None:
            session_id = user.session_id

            def _deferred_check():
                try:
                    check_or_recover_session(
                        session_id,
                        spawn_watchdog=True,
                        broadcast_overwrite_on_recover=True,
                    )
                finally:
                    connections.close_all()

            timer = threading.Timer(0.25, _deferred_check)
            timer.daemon = True
            timer.start()

    def disconnect(self, code=1000):
        # No unsubscribe needed since the channel will be deleted when the user disconnects
        print(f"SOCKET CONNECTION CLOSED")
