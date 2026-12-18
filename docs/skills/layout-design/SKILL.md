---
name: layout-design
description: Design and structure app layouts (grids, rows, columns, and containers) for custom panes and draggables using layout specifications. Use when sizing props (width/height), spanning cells, leaving holes, customizing grid templates, aligning cells, or styling containers via `containerStyle`/`propStyle`/`style`.
---

# Designing Layouts in CAVE

CAVE custom panes and draggable elements rely on a structured layout configuration to position interactive components (props). Layouts render as nested **CSS Grids**, and every style escape hatch is passed to MUI's `sx`.

**Reference examples** (open the closest one before writing a layout, then apply [Build the simplest layout that works](#build-the-simplest-layout-that-works): the examples are deliberately explicit):

| Example | Covers |
|---|---|
| `cave_api/examples/layout_sizing.py` | Width/height sources, precedence, min-width, `fullWidth` |
| `cave_api/examples/layout_grid_templates.py` | Column templates, spans, holes, nested grids, template areas |
| `cave_api/examples/layout_fine_tuning.py` | Alignment, table-like matrices, sticky headers, nested selectors, per-placement `container` |

## Layout Structure

Layout definitions reside inside a pane or draggable definition under the `layout` key:

```python
"layout": {
    "type": "grid",
    "numColumns": 2,
    "numRows": "auto",
    "data": {
        "item_1": {"type": "item", "itemId": "prop_a", "column": 1, "row": 1},
        "item_2": {"type": "item", "itemId": "prop_b", "column": 2, "row": 1},
        # Spans both columns
        "item_3": {"type": "item", "itemId": "prop_c", "column": 1, "row": 2, "columnSpan": 2},
    },
}
```

The same prop can be placed several times (different layout keys, same `itemId`); all placements share one value.

### Keys

| Key | On | Description |
|---|---|---|
| `type` | both | `"grid"` (contains other elements) or `"item"` (holds a prop). |
| `data` | grid | Child layout elements, rendered in dict order. Without it, the grid shows the props the layout leaves out (see **Props left out of a layout** below). |
| `numColumns` / `numRows` | grid | `int` or `"auto"` (default, except the **root grid of a pane or modal, which defaults to `numColumns: 1`**). Prefer explicit ints when you place items with `column`/`row` or want holes. Items placed or spanning past a fixed count fall into implicit, content-sized tracks (the validator and the dev console warn). |
| `column` / `row` | both | 1-based start position in the parent grid. Without it, the element is auto-placed. |
| `columnSpan` / `rowSpan` | both | Number of columns/rows the element spans (positive int), starting at `column`/`row`, or auto-placed without them. **The way to span.** |
| `width` / `height` | both | Any CSS size (`"240px"`, `"20rem"`). On items, sizes this placement only, *on top of* any prop-level `containerStyle` (other rules are kept). Prefer them over a `containerStyle` that only holds a size. |
| `maxWidthBy` | grid | `"grid"` (default: columns share width, `1fr`) or `"column"` (columns hug content, `auto`). In a content-sized pane, `"grid"` makes **every column as wide as the widest one**, so prefer `"column"` for many columns of uneven content. |
| `maxHeightBy` | grid | `"row"` (default: rows hug content) or `"grid"` (rows share height, `1fr`). |
| `style` | grid | CSS for the grid element, applied **last** (overrides the generated `gridTemplateColumns/Rows`, `gap: 12px`, `gridAutoFlow`). On items it is a deprecated alias of `containerStyle`. |
| `itemId` | item | The prop key to place (required). |
| `containerStyle` | item | CSS for the prop container, which **is** the grid cell (`gridArea`, alignment, borders, backgrounds, placement escape hatches...). |
| `propStyle` | item | CSS for the prop element inside the container. |
| `container` | item | Overrides the prop `container` (`vertical`, `horizontal`, `titled`, `untitled`, `minimal`, `none`) for this placement. |

Props also accept `containerStyle` and `propStyle` in their definition. Before reaching for an escape hatch, check the dedicated prop keys: `placement` (position the prop element inside its container), `fullWidth`, `container`, `height` (lists).

## Scope: where to put a style

| Set it on... | Affects | Typical use |
|---|---|---|
| Prop `containerStyle` / `propStyle` | **Every placement** of that prop, in any layout | Consistent width for a prop reused across panes/rows |
| Item `columnSpan` / `rowSpan` / `width` / `height` / `containerStyle` / `propStyle` | **That cell only** | Spans, one-off sizes, highlights |
| Grid `style` (`gridTemplateColumns`, `gap`, ...) | **Whole columns/rows** of that grid | Table-like column widths, responsive wrapping |

## Precedence (replace, never merge, except item size keys)

```
containerStyle := item.containerStyle ?? item.style ?? prop.containerStyle
propStyle      := item.propStyle ?? prop.propStyle
width          := item.containerStyle.width ?? item.width   (same for height)
cell style     := containerStyle, then width/height applied on top
cell placement := resolved line by line from all sources (see Spanning below)
```

- An item-level `containerStyle` discards the whole prop-level `containerStyle` for that cell.
- To resize one placement and keep the prop-level styles, use the item `width`/`height` keys. They override only the size.
- To override any other rule and keep the rest, merge in Python: `{**BASE_STYLE, "borderColor": "error.main"}`.

## Gotchas

- **Spanning:** use `columnSpan`/`rowSpan` with `column`/`row`. Grid placement in a style (`gridColumn`, `gridRow`, `gridArea` and their longhands) is an escape hatch for what the keys can't express, like `"1 / -1"` (full width, whatever the column count) or named template areas. It's resolved line by line (each axis has a start and an end line), so it never fights the keys:
  - **Precedence:** prop-level style < `column`/`row`/`columnSpan`/`rowSpan` < item `containerStyle` (or `propStyle` with no container) / grid `style`. Each source replaces only the lines it sets: `"3 / span 1"` replaces both, a bare `"span 2"` or `gridColumnEnd` only the end, `gridArea` all four.
  - **Within one style**, the more specific property wins regardless of key order: `gridArea` < `gridColumn`/`gridRow` < longhands.
  - Malformed values (`"1 / 2 / 3"`) are ignored, with a dev-console warning.
- **Fixed track counts:** an item placed or spanning past `numColumns`/`numRows` lands in implicit tracks sized to their content, outside `maxWidthBy`. A content-sized pane hides this, but in a width-constrained container those tracks shrink to the prop minimum width and clip. Remember that **a pane or modal root grid without `numColumns` has one column**. Set it to the count you use, or `"auto"`. Raising it on a `1fr` grid widens a content-sized pane (see `maxWidthBy`); add `maxWidthBy: "column"` if the columns differ in width.
- **`container: "none"`** (and `num` `icon`/`iconCompact` variants, which have no container): `containerStyle` is ignored, and the prop element is the grid cell. Put sizes and placement escape hatches in `propStyle`. With a container, placement in `propStyle` has no effect (dev-console warning).
- **Prop minimum width:** every prop container has a `minWidth`, currently `200px`. `width` below that does nothing unless you also set `minWidth`.
- **Holes:** leave a cell without an item and set explicit `numColumns`/`numRows` so the grid keeps its shape (or use `.` in `gridTemplateAreas`).
- **Auto-placed items** (no `column`/`row`) flow with `gridAutoFlow: "row dense"` (or `"column dense"` if `numColumns` is `"auto"`). For responsive wrapping, an explicit `numColumns` is enough; with `numColumns: "auto"`, also override `gridAutoFlow: "row"` so items wrap into rows.
- **Props left out of a layout are not shown** (the validator warns), unless a grid without `data` has room for them. When you add a prop to a pane that has a `layout`, add it to the layout too, or set `display: False` if it should stay hidden. A grid without `data` (e.g. `{"type": "grid", "numColumns": 2}`) shows the unlisted props in the order of `props`. With both `numColumns` and `numRows` fixed, it takes one per cell and leaves the rest to the next grid without `data`, and props that no grid has room for are not shown; otherwise it takes all that are left. Omitting `layout` entirely shows all props: in one column for panes and modals, in an `"auto"` grid for map features and global outputs. A pane or modal root grid without `data` and without `numColumns` also has one column, so `{"type": "grid", "numRows": 2}` there shows only 2 props.
- **Rich labels:** `help` is markdown by default, but names, subtitles and units are plain text unless `richText` is `True` (set it once in `settings.defaults`, or on a pane, grid or prop). The `layout_*.py` examples enable it app-wide so keys in labels render as code. With it on, escape a literal `$` as `"\\$"`.
- **`propStyle`** is ignored by `nested` selectors and `coordinate` props; on `dropdown` it styles the inner select.
- **`sx` features:** theme tokens (`"primary.main"`, `"background.paper"`), nested selectors (`"&:hover"`, `"& .MuiSlider-thumb"`) and spacing units (`"px": 2`) all work. Numbers ≤ 1 for `width`/`height` are percentages; prefer strings.
- **Two kinds of alignment:**
  - `justifySelf`/`alignSelf` (item `containerStyle`) or `justifyItems`/`alignItems` (grid `style`) move the *container* within its cell. They only show when the container is smaller than the cell, so give it an item `width` first.
  - Prop `placement` (`topLeft` … `bottomRight`) moves the *prop element* within its container, with no escape hatch. With `container: "none"`, the prop is the cell, so `placement` aligns it within the cell.

## Picking a technique

| Goal | Use |
|---|---|
| Same width for a prop everywhere | Prop `containerStyle: {"width": ...}` |
| One cell wider/narrower | Item `width` (keeps prop-level styles) |
| Fixed/proportional column widths | Grid `style.gridTemplateColumns` (`"repeat(3, 200px)"`, `"2fr 1fr"`, `"max-content 1fr"`) |
| Columns sized to content | Grid `maxWidthBy: "column"` |
| Wrap items as the pane narrows | Grid `style`: `gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))"` (plus `gridAutoFlow: "row"` if `numColumns` is `"auto"`); items without `column`/`row` |
| Cell across several columns/rows | Item `columnSpan`/`rowSpan` |
| Header across all columns | Item `columnSpan` equal to `numColumns`, or `containerStyle: {"gridColumn": "1 / -1"}` when the count varies |
| Dashboard-like regions | Grid `style.gridTemplateAreas` + item `containerStyle.gridArea` |
| Compact table cells | Prop `container: "untitled"` + `minWidth`, grid `gap` |
| Scrollable area with a sticky header | Grid `style: {"maxHeight": ..., "overflowY": "auto"}` + header items `containerStyle: {"position": "sticky", "top": 0, "zIndex": 1, "bgcolor": "background.paper"}` |
| Style the inside of a prop | `propStyle` with nested selectors |
| Different look for one placement | Item `container` |
| Align a cell's box in the grid | Item `width` + `containerStyle: {"justifySelf": ..., "alignSelf": ...}` |
| Align the prop inside its box | Prop `placement` |

## Build the simplest layout that works

The `layout_*.py` examples are **feature showcases**. They put settings on layout items, repeat styles cell by cell, and spell out every position, so each technique is visible in one place. When building a real app, copy the *technique*, not the verbosity. Apply these rules in order:

1. **Start with no styles.** The default grid (equal columns, rows sized to content, `12px` gap) is often enough. Add an escape hatch only for a concrete visual requirement.
2. **Prefer dedicated keys over escape hatches.** Use `columnSpan`/`rowSpan` instead of `gridColumn`/`gridRow`, item `width`/`height` instead of a `containerStyle` that only holds a size, and prop `placement` instead of alignment CSS when moving the prop element is enough.
3. **Prefer grid-level over per-cell.** If every cell in a column needs the same width, set `gridTemplateColumns` once on the grid instead of a `width` on each item.
4. **Choose the scope by intent:**
   - **The style belongs to the prop** (it should look the same wherever the prop appears, e.g. a fixed width or an emphasis border): put it in the prop definition, once.
   - **The style belongs to the placement** (`gridArea`, alignment, sticky headers, zebra rows, one-off highlights, or a size that only makes sense in this grid): put it on the layout item. These styles describe *where and how a cell sits in a particular grid*, and would be wrong in another layout that reuses the prop.
5. **Reuse style dicts.** Define constants (`STICKY = {...}`) or helpers that build items, instead of repeating literal dicts.
6. **Omit defaults:** `numColumns`/`numRows` when `"auto"` already gives the intended shape, `pin: False`, `container: "vertical"`, and so on.
7. **Omit positions only when they're implied:**
   - **Single-column grid:** drop `column`. Single-row grid: drop `row`.
   - **Drop both** only if the `data` entries are already in display order: unplaced children are placed in *dict order*, not sorted by key (`item10` declared before `item2` stays before it).
   - **When in doubt, keep explicit `column`/`row`.** A wrong order is a silent bug; an extra key is not.
   - **Keep `numColumns`/`numRows` explicit** whenever the grid has deliberate holes, or the shape isn't obvious from the items.

## Nested Grids (Subgrids)

A grid can contain other grids. Set the child's `"type"` to `"grid"`, give it a `"data"` block, and position it with `column`/`row` (and `columnSpan`/`rowSpan` to span cells), like an item.

```python
"layout": {
    "type": "grid",
    "numColumns": 2,
    "numRows": 1,
    "data": {
        "left_item": {"type": "item", "itemId": "primary_toggle", "column": 1, "row": 1},
        "right_grid_column": {
            "type": "grid",
            "column": 2,
            "row": 1,
            "numColumns": 1,
            "numRows": 2,
            "data": {
                "top_subitem": {"type": "item", "itemId": "numeric_input_1", "column": 1, "row": 1},
                "bottom_subitem": {"type": "item", "itemId": "numeric_input_2", "column": 1, "row": 2},
            },
        },
    },
}
```

The main layout is split into two columns. The left column holds `primary_toggle`; the right column holds a nested grid stacking `numeric_input_1` and `numeric_input_2`.

## Prop containers

The prop `container` controls the frame around a prop:

- `"vertical"` (default): title on top, embossed box.
- `"horizontal"`: title on the left, prop on the right.
- `"titled"`: like vertical, without the background.
- `"untitled"`: slim box without name/unit (good for table cells labelled by headers).
- `"minimal"`: no frame, background or padding, and no name/unit, but keeps the `help` button beside the prop and still takes `containerStyle` (the default for `head` props).
- `"none"`: the bare prop (no name, help or unit; `containerStyle` ignored).
