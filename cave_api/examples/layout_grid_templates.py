"""
Layout grid templates: controlling whole columns/rows, spanning cells, holes and named areas.

Panes:
- `columnTemplates`: Grid-level `style` overrides of `gridTemplateColumns` (fixed, `fr`,
  content-sized, responsive `auto-fit`), `maxWidthBy`, and `gap` tuning.
- `spansAndHoles`: Items and nested grids spanning several columns/rows, and empty cells.
- `templateAreas`: A dashboard-like arrangement with `gridTemplateAreas` + `gridArea`.

How the renderer builds a grid (the starting point that `style` overrides):
- `gridTemplateColumns`: `repeat(numColumns, minmax(max-content, 1fr))` (`auto` instead of
  `1fr` when `maxWidthBy` is `"column"`).
- `gridTemplateRows`: `repeat(numRows, minmax(min-content, auto))` (`1fr` instead of `auto` when
  `maxHeightBy` is `"grid"`).
- `gap`: `12px`; `gridAutoFlow`: `"row dense"` (`"column dense"` if `numColumns` is `"auto"`).
- The grid `style` is applied last, so any of these can be replaced.

Spanning rules:
- Span with `columnSpan`/`rowSpan`, next to `column`/`row`, on items and nested grids alike,
  whatever the prop `container`.
- Grid placement in a style (`gridColumn`, `gridRow`, `gridArea`) is an escape hatch for what the
  keys can't express, like `"1 / -1"` (full width) or named areas. It goes in the item
  `containerStyle`, in `propStyle` if the item `container` is `"none"`, or in the nested grid
  `style`, and it overrides the keys line by line (a bare `"span 2"` only replaces the end line,
  so it still starts at `column`).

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
                "data": ["columnTemplates", "spansAndHoles", "templateAreas"],
            },
            "data": {
                "columnTemplates": {
                    "icon": "md/MdViewColumn",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "spansAndHoles": {
                    "icon": "md/MdGridOn",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
                "templateAreas": {
                    "icon": "md/MdDashboard",
                    "type": "pane",
                    "variant": "wall",
                    "bar": "upperLeft",
                },
            },
        },
        "panes": {
            "paneState": {"left": {"open": "columnTemplates"}},
            "data": {
                "columnTemplates": get_column_templates_pane(),
                "spansAndHoles": get_spans_and_holes_pane(),
                "templateAreas": get_template_areas_pane(),
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 1: Column templates
# ---------------------------------------------------------------------------
# Each section is a nested grid with the same four props and a different column template.
# A header spanning all columns (`gridColumn: "1 / -1"`) titles each section.
SECTIONS = {
    "default": {
        "title": "Default: `repeat(4, minmax(max-content, 1fr))`",
        "help": "No `style`: columns share the available width equally.",
        "grid": {},
    },
    "byColumn": {
        "title": "`maxWidthBy`: `column`",
        "help": "Columns are as wide as their content (`auto` tracks) and packed to the start.",
        "grid": {"maxWidthBy": "column", "style": {"justifyContent": "start"}},
    },
    "fixed": {
        "title": "Fixed tracks: `repeat(4, 220px)`",
        "help": "Every column is exactly `220px`, regardless of the pane width.",
        "grid": {"style": {"gridTemplateColumns": "repeat(4, 220px)"}},
    },
    "fractions": {
        "title": "Fractions: `2fr 1fr 1fr 1fr`",
        "help": "The first column takes twice the free space of the others.",
        "grid": {"style": {"gridTemplateColumns": "2fr 1fr 1fr 1fr"}},
    },
    "mixed": {
        "title": "Mixed: `repeat(3, max-content) 1fr`",
        "help": "The first columns hug their content and the last one takes the remaining space.",
        "grid": {"style": {"gridTemplateColumns": "repeat(3, max-content) 1fr"}},
    },
    "responsive": {
        "title": "Responsive: `repeat(auto-fit, minmax(240px, 1fr))`",
        "help": "As many `240px+` columns as fit; items wrap to new rows when the pane is narrow. Items are placed by the grid (no `column`/`row`), and the wrapped ones land in extra rows sized to their content.",
        "grid": {"style": {"gridTemplateColumns": "repeat(auto-fit, minmax(240px, 1fr))"}},
        "auto_place": True,
    },
    "gaps": {
        "title": "Custom gaps: `columnGap: 40px`, `rowGap: 4px`",
        "help": "`gap`, `columnGap` and `rowGap` replace the default `12px` spacing.",
        "grid": {"style": {"columnGap": "40px", "rowGap": "4px"}},
    },
}
FIELDS = {
    "cost": {"name": "Cost", "unit": "\\$", "value": 120},
    "weight": {"name": "Weight", "unit": "kg", "value": 3.4},
    "volume": {"name": "Volume", "unit": "m³", "value": 0.08},
    "leadTime": {"name": "Lead Time", "unit": "days", "value": 5},
}


def get_column_templates_pane():
    props = {}
    values = {}
    layout_data = {}
    for section_idx, (section_key, section) in enumerate(SECTIONS.items(), start=1):
        head_key = f"{section_key}Head"
        props[head_key] = {"name": section["title"], "type": "head", "help": section["help"]}
        section_data = {
            "head": {
                "type": "item",
                "itemId": head_key,
                "row": 1,
                # Span every column of the section grid (`-1` is the last grid line)
                "containerStyle": {"gridColumn": "1 / -1"},
            },
        }
        for field_idx, (field_key, field) in enumerate(FIELDS.items(), start=1):
            prop_key = f"{section_key}_{field_key}"
            props[prop_key] = {"name": field["name"], "type": "num", "unit": field["unit"]}
            values[prop_key] = field["value"]
            item = {"type": "item", "itemId": prop_key}
            # Without `column`/`row`, CSS auto-placement wraps the items (the head keeps row 1)
            if not section.get("auto_place"):
                item.update({"column": field_idx, "row": 2})
            section_data[field_key] = item
        # Single-column grid: only `row` is needed (the keys don't sort in display order)
        layout_data[section_key] = {
            "type": "grid",
            "row": section_idx,
            "numColumns": len(FIELDS),
            "numRows": 2,
            "data": section_data,
            **section["grid"],
        }
    return {
        "name": "Column Templates",
        "props": props,
        "values": values,
        "layout": {
            "type": "grid",
            "numColumns": 1,
            "numRows": len(SECTIONS),
            "data": layout_data,
            # Separate the sections more than the default gap
            "style": {"rowGap": "32px"},
        },
    }


# ---------------------------------------------------------------------------
# Pane 2: Spans and holes
# ---------------------------------------------------------------------------
#   col:    1            2            3            4
# row 1 | header ------------------------------------------- |
# row 2 | region     | budget ------------------| (hole)     |
# row 3 | (region)   | modes grid ----------------------------|
# row 4 | (hole)     | progress (container: "none") -----------|
def get_spans_and_holes_pane():
    return {
        "name": "Spans & Holes",
        "props": {
            "header": {
                "name": "Full-width header (`gridColumn: 1 / -1`)",
                "type": "head",
                "help": "Spans every column, whatever `numColumns` is: an escape hatch, as `columnSpan` needs a fixed count. The empty cells at row 2/column 4 and row 4/column 1 are holes: no item is placed there, and `numColumns`/`numRows` are explicit so the grid keeps its shape.",
            },
            "region": {
                "name": "Region (`rowSpan: 2`)",
                "type": "selector",
                "variant": "radio",
                "options": {
                    "north": {"name": "North"},
                    "south": {"name": "South"},
                    "east": {"name": "East"},
                    "west": {"name": "West"},
                    "central": {"name": "Central"},
                },
            },
            "budget": {
                "name": "Budget (`columnSpan: 2`)",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 1000,
                "unit": "\\$",
            },
            "air": {"name": "Air", "type": "toggle"},
            "sea": {"name": "Sea", "type": "toggle"},
            "rail": {"name": "Rail", "type": "toggle"},
            "progress": {
                "name": "Progress (`columnSpan: 3`, no container)",
                "type": "num",
                "variant": "slider",
                "minValue": 0,
                "maxValue": 100,
                # With `container: "none"`, the prop element is the grid cell: `containerStyle`
                # is ignored, and styles for the cell go in `propStyle`. The span keys work the
                # same with or without a container.
                "container": "none",
                "propStyle": {"px": 2},
            },
        },
        "values": {
            "region": ["north"],
            "budget": 400,
            "air": True,
            "sea": False,
            "rail": True,
            "progress": 70,
        },
        "layout": {
            "type": "grid",
            "numColumns": 4,
            "numRows": 4,
            "data": {
                "header": {
                    "type": "item",
                    "itemId": "header",
                    "row": 1,
                    "containerStyle": {"gridColumn": "1 / -1"},
                },
                "region": {
                    "type": "item",
                    "itemId": "region",
                    "column": 1,
                    "row": 2,
                    "rowSpan": 2,
                },
                "budget": {
                    "type": "item",
                    "itemId": "budget",
                    "column": 2,
                    "row": 2,
                    "columnSpan": 2,
                },
                # A nested grid spans cells like an item
                "modes": {
                    "type": "grid",
                    "column": 2,
                    "row": 3,
                    "columnSpan": 3,
                    "numColumns": 3,
                    "numRows": 1,
                    # Single-row grid: only `column` is needed (`rail` sorts before `sea`)
                    "data": {
                        "air": {"type": "item", "itemId": "air", "column": 1},
                        "sea": {"type": "item", "itemId": "sea", "column": 2},
                        "rail": {"type": "item", "itemId": "rail", "column": 3},
                    },
                },
                "progress": {
                    "type": "item",
                    "itemId": "progress",
                    "column": 2,
                    "row": 4,
                    "columnSpan": 3,
                },
            },
        },
    }


# ---------------------------------------------------------------------------
# Pane 3: Template areas
# ---------------------------------------------------------------------------
# Named areas make complex arrangements readable. Items are placed with `gridArea`, which sets
# all four grid lines, so `column`/`row` aren't needed (they would be overridden). A `.` marks a
# hole.
def get_template_areas_pane():
    return {
        "name": "Template Areas",
        "props": {
            "title": {
                "name": "Scenario Dashboard",
                "type": "head",
                "help": 'Placed with `gridTemplateAreas`: `"title title title" "filters notes notes" "filters . kpi"`.',
            },
            "filters": {
                "name": "Filters",
                "type": "selector",
                "variant": "checkbox",
                "options": {
                    "food": {"name": "Food"},
                    "apparel": {"name": "Apparel"},
                    "electronics": {"name": "Electronics"},
                    "furniture": {"name": "Furniture"},
                    "toys": {"name": "Toys"},
                    "tools": {"name": "Tools"},
                },
            },
            "notes": {"name": "Notes", "type": "text", "variant": "textarea", "rows": 5},
            "kpi": {
                "name": "Service Level",
                "type": "num",
                "variant": "icon",
                "icon": "md/MdVerified",
                "unit": "%",
                # `icon` variants have no container, so the area goes in `propStyle`. Without a
                # container the prop is the grid cell, so `placement` aligns it within the area.
                "placement": "right",
                "propStyle": {"gridArea": "kpi"},
            },
        },
        "values": {
            "filters": ["food", "apparel"],
            "notes": "The empty `.` cell to the left of the KPI is a hole.",
            "kpi": 97.5,
        },
        "layout": {
            "type": "grid",
            "numColumns": 3,
            "numRows": 3,
            "style": {
                "gridTemplateColumns": "260px 1fr 1fr",
                "gridTemplateAreas": '"title title title" "filters notes notes" "filters . kpi"',
            },
            "data": {
                "title": {
                    "type": "item",
                    "itemId": "title",
                    "containerStyle": {"gridArea": "title"},
                },
                "filters": {
                    "type": "item",
                    "itemId": "filters",
                    "containerStyle": {"gridArea": "filters"},
                },
                "notes": {
                    "type": "item",
                    "itemId": "notes",
                    "containerStyle": {"gridArea": "notes"},
                },
                "kpi": {"type": "item", "itemId": "kpi"},
            },
        },
    }
