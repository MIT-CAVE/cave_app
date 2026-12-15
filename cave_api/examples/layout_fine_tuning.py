"""
Layout fine-tuning: escape hatches beyond sizing.

Panes:
- `alignment`: Aligning cells inside their grid area (`justifySelf`/`alignSelf` per item,
  `justifyItems`/`alignItems` per grid).
- `table`: A spreadsheet-like matrix: compact `untitled` cells, row/column headers, a sticky
  header row inside a scrollable grid, zebra rows and a highlighted cell.
- `visuals`: Styling prop internals with nested selectors, hover effects, emphasis borders, and
  overriding the prop `container` for a single placement.

Every style escape hatch (`style`, `containerStyle`, `propStyle`) is passed to MUI's `sx`, so:
- Theme tokens work as values (e.g. `"primary.main"`, `"background.paper"`, `"action.hover"`).
- Nested selectors work as keys (e.g. `"&:hover"`, `"& .MuiSlider-thumb"`).
- Spacing shorthands work (e.g. `"px": 2` → `16px` of horizontal padding).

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
                "data": ["alignment", "table", "visuals"],
            },
            "data": {
                "alignment": {
                    "icon": "md/MdFormatAlignCenter",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "table": {
                    "icon": "md/MdTableChart",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "visuals": {
                    "icon": "md/MdPalette",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
            },
        },
        "panes": {
            "paneState": {"left": {"open": "alignment"}},
            "data": {
                "alignment": get_alignment_pane(),
                "table": get_table_pane(),
                "visuals": get_visuals_pane(),
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 1: Alignment
# ---------------------------------------------------------------------------
# Alignment only shows when a cell is smaller than its grid area, so the cells below get a fixed
# item `width` and the tall `reference` cell makes the row taller than the others.
# The width is an item key, not a prop setting: it exists only to make alignment visible in these
# grids, so it belongs to the placement. Alignment rules always belong to the placement.
# Using the `width` key (not `containerStyle.width`) leaves `containerStyle` for alignment only.
NARROW = "220px"


def get_alignment_pane():
    # Single-row grid: only `column` is needed (the keys don't sort in display order)
    def aligned_item(item_id, column, **alignment):
        return {
            "type": "item",
            "itemId": item_id,
            "column": column,
            "width": NARROW,
            "containerStyle": alignment,
        }

    return {
        "name": "Alignment",
        "props": {
            "itemHead": {
                "name": "Per item: `justifySelf` / `alignSelf`",
                "type": "head",
                "help": "Set in the item `containerStyle`. The tall cell on the left sets the row height; by default (`stretch`) other cells fill it.",
            },
            "reference": {
                "name": "Tall Reference",
                "type": "text",
                "variant": "textarea",
                "rows": 8,
            },
            "start": {"name": "`start` / `start`", "type": "num"},
            "center": {"name": "`center` / `center`", "type": "num"},
            "end": {"name": "`end` / `end`", "type": "num"},
            "gridHead": {
                "name": "Per grid: `justifyItems` / `alignItems`",
                "type": "head",
                "help": "Set once in the grid `style` to align every cell of that grid.",
            },
            "gridA": {"name": "Centered A", "type": "toggle"},
            "gridB": {"name": "Centered B", "type": "toggle"},
            "gridC": {"name": "Centered C", "type": "toggle"},
            "centeredHead": {
                "name": "Centered header text",
                "type": "head",
                "help": "The header title inherits `textAlign` from its `propStyle`.",
                "propStyle": {"textAlign": "center"},
            },
        },
        "values": {
            "reference": "This tall cell makes the whole row tall.",
            "start": 1,
            "center": 2,
            "end": 3,
            "gridA": True,
            "gridB": False,
            "gridC": True,
        },
        "layout": {
            "type": "grid",
            "numColumns": 1,
            "numRows": 5,
            "data": {
                "itemHead": {"type": "item", "itemId": "itemHead", "row": 1},
                "perItem": {
                    "type": "grid",
                    "row": 2,
                    "numColumns": 4,
                    "numRows": 1,
                    "data": {
                        "reference": {"type": "item", "itemId": "reference", "column": 1},
                        "start": aligned_item("start", 2, justifySelf="start", alignSelf="start"),
                        "center": aligned_item(
                            "center", 3, justifySelf="center", alignSelf="center"
                        ),
                        "end": aligned_item("end", 4, justifySelf="end", alignSelf="end"),
                    },
                },
                "gridHead": {"type": "item", "itemId": "gridHead", "row": 3},
                "perGrid": {
                    "type": "grid",
                    "row": 4,
                    "numColumns": 3,
                    "numRows": 1,
                    "style": {"justifyItems": "center", "alignItems": "center"},
                    # No `column`/`row`: the keys already sort in display order
                    "data": {
                        "gridA": {"type": "item", "itemId": "gridA", "width": NARROW},
                        "gridB": {"type": "item", "itemId": "gridB", "width": NARROW},
                        "gridC": {"type": "item", "itemId": "gridC", "width": NARROW},
                    },
                },
                "centeredHead": {"type": "item", "itemId": "centeredHead", "row": 5},
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 2: Table-like matrix
# ---------------------------------------------------------------------------
PRODUCTS = {
    "apple": "Apple",
    "banana": "Banana",
    "cherry": "Cherry",
    "date": "Date",
    "elderberry": "Elderberry",
    "fig": "Fig",
    "grape": "Grape",
    "honeydew": "Honeydew",
    "kiwi": "Kiwi",
    "lemon": "Lemon",
}
COLUMNS = {
    "price": {"name": "Price (\\$)", "type": "num", "value": 1.5},
    "stock": {"name": "Stock (units)", "type": "num", "value": 120},
    # Toggles are shorter than the number inputs in the same row, so they are centered vertically
    "active": {"name": "Active", "type": "toggle", "value": True, "placement": "left"},
}
# Stick the header row to the top of the scrollable grid. A background is required, or the
# scrolled cells would show through.
STICKY = {"position": "sticky", "top": 0, "zIndex": 1, "bgcolor": "background.paper"}
# Zebra rows. Cells are `Paper` containers, which the dark theme lightens with an elevation
# overlay (`backgroundImage`), while row headers have no `Paper`. Removing the overlay and setting
# an explicit color on every cell of a row, header included, makes the whole row match.
ZEBRA = (
    {"bgcolor": "background.paper", "backgroundImage": "none"},
    {"bgcolor": "action.selected", "backgroundImage": "none"},
)
HIGHLIGHT = {"outline": "2px solid", "outlineColor": "warning.main"}


def get_table_pane():
    props = {
        "corner": {"name": "Product", "type": "head"},
    }
    values = {}
    layout_data = {
        "corner": {
            "type": "item",
            "itemId": "corner",
            "column": 1,
            "row": 1,
            "containerStyle": STICKY,
        },
    }
    for col_idx, (col_key, col) in enumerate(COLUMNS.items(), start=2):
        head_key = f"{col_key}Head"
        props[head_key] = {"name": col["name"], "type": "head"}
        layout_data[head_key] = {
            "type": "item",
            "itemId": head_key,
            "column": col_idx,
            "row": 1,
            "containerStyle": STICKY,
        }
    for row_idx, (product_key, product_name) in enumerate(PRODUCTS.items(), start=2):
        row_style = ZEBRA[row_idx % 2]
        row_head_key = f"{product_key}Head"
        props[row_head_key] = {"name": product_name, "type": "head", "variant": "row"}
        layout_data[row_head_key] = {
            "type": "item",
            "itemId": row_head_key,
            "column": 1,
            "row": row_idx,
            "containerStyle": row_style,
        }
        for col_idx, (col_key, col) in enumerate(COLUMNS.items(), start=2):
            prop_key = f"{product_key}_{col_key}"
            # `untitled` drops the prop name: the row/column headers already label the cell
            props[prop_key] = {
                "name": f"{product_name} {col['name']}",
                "type": col["type"],
                "container": "untitled",
            }
            if "placement" in col:
                props[prop_key]["placement"] = col["placement"]
            values[prop_key] = col["value"]
            cell_style = {"minWidth": "140px", **row_style}
            if product_key == "cherry" and col_key == "stock":
                cell_style.update(HIGHLIGHT)
            layout_data[prop_key] = {
                "type": "item",
                "itemId": prop_key,
                "column": col_idx,
                "row": row_idx,
                "containerStyle": cell_style,
            }
    props["cherryHelp"] = {
        "name": "Highlighted: Cherry stock is low",
        "type": "head",
        "help": "Cells are `untitled` containers with `minWidth: 140px`. Rows alternate two `bgcolor`s (with `backgroundImage: none` to drop the elevation overlay of `Paper` containers), one cell has an `outline`, and the header row is `position: sticky` inside a grid with `maxHeight` + `overflowY: auto`.",
    }
    return {
        "name": "Table-like Matrix",
        "props": props,
        "values": values,
        "layout": {
            "type": "grid",
            "numColumns": 1,
            "numRows": 2,
            # No `column`/`row`: single column, and the keys already sort in display order
            "data": {
                "cherryHelp": {"type": "item", "itemId": "cherryHelp"},
                "matrix": {
                    "type": "grid",
                    "numColumns": len(COLUMNS) + 1,
                    "numRows": len(PRODUCTS) + 1,
                    "data": layout_data,
                    "style": {
                        "gridTemplateColumns": f"max-content repeat({len(COLUMNS)}, minmax(140px, 1fr))",
                        "gap": "4px 8px",
                        "maxHeight": "420px",
                        "overflowY": "auto",
                    },
                },
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 3: Visuals
# ---------------------------------------------------------------------------
def get_visuals_pane():
    return {
        "name": "Visual Tweaks",
        "props": {
            "internalsHead": {
                "name": "Styling prop internals (`propStyle` + nested selectors)",
                "type": "head",
                "help": "Target MUI class names inside the prop element, e.g. `& .MuiSlider-thumb`.",
            },
            "plainSlider": {
                "name": "Default Slider",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 100,
            },
            "styledSlider": {
                "name": "Styled Slider",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 100,
                # Sliders hide their track (`.MuiSlider-track`), so only the rail and thumb show
                "propStyle": {
                    "& .MuiSlider-rail": {"height": "8px"},
                    "& .MuiSlider-thumb": {"borderRadius": "4px", "bgcolor": "secondary.main"},
                },
            },
            "emphasisHead": {
                "name": "Emphasis and hover (`containerStyle`)",
                "type": "head",
                "help": "Borders, backgrounds and `&:hover` rules on the container draw attention to key inputs.",
            },
            # The styles below live in the prop definitions on purpose: emphasis, hover and
            # dimming describe the prop itself, so they should follow it into any layout.
            # Placement-specific styles (spans, alignment, sticky headers, zebra rows) go on
            # layout items instead (see the other panes).
            "keyInput": {
                "name": "Key Input",
                "type": "num",
                "unit": "\\$",
                "containerStyle": {
                    "border": "2px solid",
                    "borderColor": "warning.main",
                    "bgcolor": "rgba(255, 167, 38, 0.08)",
                },
            },
            "hoverInput": {
                "name": "Hover Me",
                "type": "num",
                "unit": "\\$",
                "containerStyle": {
                    "transition": "box-shadow 0.2s, transform 0.2s",
                    "&:hover": {"boxShadow": 8, "transform": "translateY(-2px)"},
                },
            },
            "dimmedInput": {
                "name": "De-emphasized",
                "type": "num",
                "unit": "\\$",
                "containerStyle": {"opacity": 0.5},
            },
            "containerHead": {
                "name": "Same prop, different `container` per placement",
                "type": "head",
                "help": "The layout item `container` overrides the prop `container` for that placement only.",
            },
            "capacity": {"name": "Capacity", "type": "num", "unit": "pallets"},
        },
        "values": {
            "plainSlider": 30,
            "styledSlider": 70,
            "keyInput": 1000,
            "hoverInput": 250,
            "dimmedInput": 5,
            "capacity": 48,
        },
        "layout": {
            "type": "grid",
            "numColumns": 4,
            "numRows": 6,
            "data": {
                "internalsHead": {
                    "type": "item",
                    "itemId": "internalsHead",
                    "row": 1,
                    # Already starts at column 1, so `column` isn't needed
                    "containerStyle": {"gridColumn": "1 / -1"},
                },
                "plainSlider": {"type": "item", "itemId": "plainSlider", "column": 1, "row": 2},
                "styledSlider": {"type": "item", "itemId": "styledSlider", "column": 2, "row": 2},
                "emphasisHead": {
                    "type": "item",
                    "itemId": "emphasisHead",
                    "row": 3,
                    # Already starts at column 1, so `column` isn't needed
                    "containerStyle": {"gridColumn": "1 / -1"},
                },
                "keyInput": {"type": "item", "itemId": "keyInput", "column": 1, "row": 4},
                "hoverInput": {"type": "item", "itemId": "hoverInput", "column": 2, "row": 4},
                "dimmedInput": {"type": "item", "itemId": "dimmedInput", "column": 3, "row": 4},
                "containerHead": {
                    "type": "item",
                    "itemId": "containerHead",
                    "row": 5,
                    # Already starts at column 1, so `column` isn't needed
                    "containerStyle": {"gridColumn": "1 / -1"},
                },
                "capacityVertical": {"type": "item", "itemId": "capacity", "column": 1, "row": 6},
                "capacityHorizontal": {
                    "type": "item",
                    "itemId": "capacity",
                    "column": 2,
                    "row": 6,
                    "container": "horizontal",
                },
                "capacityTitled": {
                    "type": "item",
                    "itemId": "capacity",
                    "column": 3,
                    "row": 6,
                    "container": "titled",
                },
                "capacityNone": {
                    "type": "item",
                    "itemId": "capacity",
                    "column": 4,
                    "row": 6,
                    "container": "none",
                },
            },
        },
    }
