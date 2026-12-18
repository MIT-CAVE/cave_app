"""
Layout sizing: where the width (and height) of a prop can be set, and which setting wins.

Panes:
- `widthSources`: The four places to size a prop (prop-level `containerStyle`, item-level
  `containerStyle`, item-level `width` and grid-level `gridTemplateColumns`) and the scope of each.
- `precedence`: How conflicting settings resolve. Item-level styles *replace* prop-level styles
  (they never merge), except item `width`/`height`, which override only the size on top of them.
  `containerStyle.width` beats the item `width`.
- `compactSizing`: Going below the default `200px` minimum width of a prop container, fixed
  heights and `fullWidth` vs a fixed `propStyle` width.

Rules of thumb:
- Prop-level `containerStyle` / `propStyle` → every placement of that prop in any layout.
- Item-level `width` / `height` / `containerStyle` / `propStyle` → that single grid cell only.
- Grid-level `style` (e.g. `gridTemplateColumns`) → whole columns/rows of that grid.
- With `container: "none"`, `containerStyle` is ignored; only `propStyle` applies.

Showcase, not a template: settings are placed on layout items and spelled out cell by cell so
each technique is visible. When building an app, follow "Build the simplest layout that works"
in `docs/skills/layout-design/SKILL.md`: prefer grid-level rules over per-cell ones, put a style
in the prop when it belongs to the prop (same everywhere it appears) and on the layout item only
when it belongs to that placement, and omit defaults.
"""


def execute_command(session_data, socket, command="init", **kwargs):
    return {
        "settings": {
            "iconUrl": "https://react-icons.mitcave.com/5.4.0",
            # Rich labels (names, units, option names) app-wide, so keys and CSS values in the
            # labels render as code. A literal `$` must then be escaped (`"\\$"`).
            "defaults": {"richText": True},
        },
        "appBar": {
            "order": {
                "data": ["widthSources", "precedence", "compactSizing"],
            },
            "data": {
                "widthSources": {
                    "icon": "md/MdStraighten",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "precedence": {
                    "icon": "md/MdLayers",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "compactSizing": {
                    "icon": "md/MdCompress",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
            },
        },
        "panes": {
            "paneState": {"left": {"open": "widthSources"}},
            "data": {
                "widthSources": get_width_sources_pane(),
                "precedence": get_precedence_pane(),
                "compactSizing": get_compact_sizing_pane(),
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 1: Width sources
# ---------------------------------------------------------------------------
# Each row of the grid demonstrates one way of setting the width of a prop.
# Column 1 holds a row header describing the technique, columns 2-4 hold the props.
def get_width_sources_pane():
    return {
        "name": "Width Sources",
        "props": {
            "defaultHead": {
                "name": "Default",
                "type": "head",
                "variant": "row",
                "help": "No width set: each prop stretches to fill its grid cell.",
            },
            "propLevelHead": {
                "name": "Prop `containerStyle`",
                "type": "head",
                "variant": "row",
                "help": "Set in the prop definition: applies to *every* placement of the prop.",
            },
            "itemLevelHead": {
                "name": "Item `containerStyle`",
                "type": "head",
                "variant": "row",
                "help": "Set in the layout item: applies to *this* cell only.",
            },
            "itemWidthHead": {
                "name": "Item `width`",
                "type": "head",
                "variant": "row",
                "help": "Sizes this cell only. Unlike an item `containerStyle`, it keeps any prop-level `containerStyle` rules.",
            },
            "defaultA": {"name": "Value A", "type": "num", "unit": "\\$"},
            "defaultB": {"name": "Value B", "type": "num", "unit": "\\$"},
            "defaultC": {"name": "Value C", "type": "num", "unit": "\\$"},
            # Prop-level width: every placement of `sharedWeight` below is `260px` wide,
            # without repeating the setting in each layout item.
            "sharedWeight": {
                "name": "Shared Weight",
                "type": "num",
                "unit": "kg",
                "containerStyle": {"width": "260px"},
            },
            "volume": {"name": "Volume", "type": "num", "unit": "m³"},
            "price": {"name": "Price", "type": "num", "unit": "\\$"},
            "margin": {"name": "Margin", "type": "num", "unit": "%"},
        },
        "values": {
            "defaultA": 10,
            "defaultB": 20,
            "defaultC": 30,
            # Duplicated placements of the same prop share a single value
            "sharedWeight": 2.5,
            "volume": 0.12,
            "price": 99.9,
            "margin": 35,
        },
        "layout": {
            "type": "grid",
            "numColumns": 4,
            "numRows": 4,
            "data": {
                # Row 1: Default sizing
                "defaultHead": {"type": "item", "itemId": "defaultHead", "column": 1, "row": 1},
                "defaultA": {"type": "item", "itemId": "defaultA", "column": 2, "row": 1},
                "defaultB": {"type": "item", "itemId": "defaultB", "column": 3, "row": 1},
                "defaultC": {"type": "item", "itemId": "defaultC", "column": 4, "row": 1},
                # Row 2: The same prop placed twice; both placements inherit the prop-level width
                "propLevelHead": {"type": "item", "itemId": "propLevelHead", "column": 1, "row": 2},
                "sharedWeight1": {"type": "item", "itemId": "sharedWeight", "column": 2, "row": 2},
                "sharedWeight2": {"type": "item", "itemId": "sharedWeight", "column": 3, "row": 2},
                # Row 3: Item-level `containerStyle` affects only this placement. Note that it
                # replaces the prop-level `containerStyle` of `sharedWeight` for this cell.
                "itemLevelHead": {"type": "item", "itemId": "itemLevelHead", "column": 1, "row": 3},
                "sharedWeight3": {
                    "type": "item",
                    "itemId": "sharedWeight",
                    "column": 2,
                    "row": 3,
                    "containerStyle": {"width": "380px"},
                },
                # A size-only `containerStyle` is shown here for the technique. In an app, prefer
                # the item `width` key (row 4), which also keeps any prop-level `containerStyle`.
                "volume": {
                    "type": "item",
                    "itemId": "volume",
                    "column": 3,
                    "row": 3,
                    "containerStyle": {"width": "220px"},
                },
                # Row 4: Item-level `width` (and `height`) size this cell only. They are applied on
                # top of the prop-level `containerStyle` instead of replacing it. If the item also
                # sets `containerStyle.width`, that value wins.
                "itemWidthHead": {"type": "item", "itemId": "itemWidthHead", "column": 1, "row": 4},
                "price": {
                    "type": "item",
                    "itemId": "price",
                    "column": 2,
                    "row": 4,
                    "width": "240px",
                },
                "margin": {
                    "type": "item",
                    "itemId": "margin",
                    "column": 3,
                    "row": 4,
                    "width": "320px",
                },
            },
            # Grid-level sizing: the 4th technique. `style` is applied last to the CSS grid, so
            # it overrides the generated `gridTemplateColumns`. Here the header column hugs its
            # content and the prop columns share the remaining space, but never get narrower
            # than their widest cell (so a fixed-width cell can't overflow into the next one).
            # See `layout_grid_templates.py` for many more template patterns.
            "style": {
                "gridTemplateColumns": "max-content repeat(3, minmax(max-content, 1fr))",
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 2: Precedence
# ---------------------------------------------------------------------------
# Resolution order used by the layout renderer for an item:
#   containerStyle := item.containerStyle ?? item.style (deprecated) ?? prop.containerStyle
#   propStyle      := item.propStyle ?? prop.propStyle
#   width          := item.containerStyle.width ?? item.width
# The first non-null value wins and is used *as is*: nothing is merged. The one exception is the
# item `width`/`height` keys: they are applied *on top of* the resolved `containerStyle`, so they
# override only the size and keep every other prop-level rule.
HIGHLIGHT = {"width": "300px", "borderLeft": "6px solid", "borderLeftColor": "primary.main"}


def get_precedence_pane():
    return {
        "name": "Style Precedence",
        "props": {
            "inheritHead": {
                "name": "Inherited",
                "type": "head",
                "variant": "row",
                "help": "No item-level style: the prop-level `containerStyle` (width + left border) applies.",
            },
            "replaceHead": {
                "name": "Replaced",
                "type": "head",
                "variant": "row",
                "help": "Item `containerStyle` replaces the prop-level one: the width changes *and* the border is lost.",
            },
            "overrideWidthHead": {
                "name": "Item `width` on top",
                "type": "head",
                "variant": "row",
                "help": "Item `width` overrides only the width: the prop-level border is kept. To override a non-size rule and keep the rest, merge the dicts yourself in an item `containerStyle`: `{**HIGHLIGHT, 'borderLeftColor': 'error.main'}`.",
            },
            "widthHead": {
                "name": "`containerStyle.width` vs `width`",
                "type": "head",
                "variant": "row",
                "help": "Both are set on the item: `containerStyle.width` (420px) wins over `width` (220px).",
            },
            "propStyleHead": {
                "name": "Item `propStyle`",
                "type": "head",
                "variant": "row",
                "help": "Same rule for `propStyle`: the item-level value replaces the prop-level one for that cell.",
            },
            "highlighted": {
                "name": "Highlighted Input",
                "type": "num",
                "unit": "units",
                "containerStyle": HIGHLIGHT,
            },
            "plain": {"name": "Plain Input", "type": "num", "unit": "units"},
            "slider": {
                "name": "Styled Slider",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 100,
                # Nested selectors are supported by every style escape hatch (MUI `sx`). Sliders
                # hide their track, so the thumb is styled instead.
                "propStyle": {"& .MuiSlider-thumb": {"bgcolor": "warning.main"}},
            },
        },
        "values": {"highlighted": 42, "plain": 7, "slider": 60},
        "layout": {
            "type": "grid",
            "numColumns": 3,
            "numRows": 5,
            # The header column hugs its content, and the prop columns share the rest equally
            # (never narrower than their widest cell), so both sliders in row 5 match in width
            "style": {"gridTemplateColumns": "max-content repeat(2, minmax(max-content, 1fr))"},
            "data": {
                "inheritHead": {"type": "item", "itemId": "inheritHead", "column": 1, "row": 1},
                "inherit": {"type": "item", "itemId": "highlighted", "column": 2, "row": 1},
                "replaceHead": {"type": "item", "itemId": "replaceHead", "column": 1, "row": 2},
                "replace": {
                    "type": "item",
                    "itemId": "highlighted",
                    "column": 2,
                    "row": 2,
                    "containerStyle": {"width": "420px"},
                },
                "overrideWidthHead": {
                    "type": "item",
                    "itemId": "overrideWidthHead",
                    "column": 1,
                    "row": 3,
                },
                # Simplest way to resize one placement while keeping the prop-level styles
                "overrideWidth": {
                    "type": "item",
                    "itemId": "highlighted",
                    "column": 2,
                    "row": 3,
                    "width": "420px",
                },
                "widthHead": {"type": "item", "itemId": "widthHead", "column": 1, "row": 4},
                "width": {
                    "type": "item",
                    "itemId": "plain",
                    "column": 2,
                    "row": 4,
                    "width": "220px",
                    "containerStyle": {"width": "420px"},
                },
                "propStyleHead": {"type": "item", "itemId": "propStyleHead", "column": 1, "row": 5},
                "sliderInherit": {"type": "item", "itemId": "slider", "column": 2, "row": 5},
                "sliderReplace": {
                    "type": "item",
                    "itemId": "slider",
                    "column": 3,
                    "row": 5,
                    "propStyle": {"& .MuiSlider-thumb": {"bgcolor": "success.main"}},
                },
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 3: Compact sizing (min-width, height, fullWidth)
# ---------------------------------------------------------------------------
# Prop containers have a default `minWidth` of `200px`, so `width` values below that are
# ignored unless `minWidth` is lowered as well.
COMPACT = {"width": "120px", "minWidth": "120px"}


def get_compact_sizing_pane():
    return {
        "name": "Compact Sizing",
        "props": {
            "minWidthHead": {
                "name": "Below the `200px` floor",
                "type": "head",
                "help": "The first toggle only sets `width: 120px` and stays at `200px`. The others also lower `minWidth`.",
            },
            "toggleA": {"name": "Floor", "type": "toggle", "containerStyle": {"width": "120px"}},
            "toggleB": {"name": "North", "type": "toggle", "containerStyle": COMPACT},
            "toggleC": {"name": "South", "type": "toggle", "containerStyle": COMPACT},
            "toggleD": {"name": "East", "type": "toggle", "containerStyle": COMPACT},
            "heightHead": {
                "name": "Fixed heights",
                "type": "head",
                "help": "Item-level `height` fixes the height of a single cell. Rows are as tall as their tallest cell (`maxHeightBy: 'row'`).",
            },
            "notes": {"name": "Notes", "type": "text", "variant": "textarea", "rows": 6},
            "shortField": {"name": "Short Cell", "type": "num", "unit": "units"},
            "tallField": {"name": "Tall Cell", "type": "num", "unit": "units"},
            "fullWidthHead": {
                "name": "`fullWidth` vs a fixed `propStyle` width",
                "type": "head",
                "help": "Sliders fill their container by default (`fullWidth: true`). A `propStyle.width` sizes the prop element itself and takes precedence over `fullWidth`.",
            },
            "sliderFull": {
                "name": "Slider (`fullWidth`)",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 10,
                # The default for sliders, spelled out for contrast with the next one
                "fullWidth": True,
            },
            "sliderFixed": {
                "name": "Slider (`propStyle` width)",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 10,
                # Room for the track and the number input beside it (about half of the width)
                "propStyle": {"width": "280px"},
            },
        },
        "values": {
            "toggleA": True,
            "toggleB": True,
            "toggleC": False,
            "toggleD": True,
            "notes": "A tall textarea makes its whole row tall.",
            "shortField": 1,
            "tallField": 2,
            "sliderFull": 4,
            "sliderFixed": 4,
        },
        "layout": {
            "type": "grid",
            "numColumns": 1,
            "numRows": 6,
            # Single-column grid: only `row` is needed (the keys don't sort in display order)
            "data": {
                "minWidthHead": {"type": "item", "itemId": "minWidthHead", "row": 1},
                # A nested grid sized to its content, so compact cells stay compact
                "toggles": {
                    "type": "grid",
                    "row": 2,
                    "numColumns": 4,
                    "numRows": 1,
                    "maxWidthBy": "column",
                    "style": {"justifyContent": "start"},
                    # No `column`/`row`: the keys already sort in display order
                    "data": {
                        "toggleA": {"type": "item", "itemId": "toggleA"},
                        "toggleB": {"type": "item", "itemId": "toggleB"},
                        "toggleC": {"type": "item", "itemId": "toggleC"},
                        "toggleD": {"type": "item", "itemId": "toggleD"},
                    },
                },
                "heightHead": {"type": "item", "itemId": "heightHead", "row": 3},
                "heights": {
                    "type": "grid",
                    "row": 4,
                    "numColumns": 3,
                    "numRows": 1,
                    # No `column`/`row`: the keys already sort in display order
                    "data": {
                        "notes": {"type": "item", "itemId": "notes"},
                        # Fixed heights below the content height (~128px here) clip the prop
                        "shortField": {"type": "item", "itemId": "shortField", "height": "140px"},
                        # Without a height, a cell stretches to the height of its row
                        "tallField": {"type": "item", "itemId": "tallField"},
                    },
                },
                "fullWidthHead": {"type": "item", "itemId": "fullWidthHead", "row": 5},
                "sliders": {
                    "type": "grid",
                    "row": 6,
                    "numColumns": 2,
                    "numRows": 1,
                    # Single-row grid: only `column` is needed (`sliderFixed` sorts first)
                    "data": {
                        "sliderFull": {"type": "item", "itemId": "sliderFull", "column": 1},
                        "sliderFixed": {"type": "item", "itemId": "sliderFixed", "column": 2},
                    },
                },
            },
        },
    }
