# `sumi` MCP Tools Reference

Exact tool inventory verified against `sumi-mcp.exe` v1.1.1 (77 standalone tools + 3 attach-only window tools).

## Coordinates, Previews & Batch Conventions

- **Origin**: Top-left corner `(0, 0)` in canvas pixels (`+X` right, `+Y` down).
- **Bounds**: `[x0, y0, x1, y1]` with right (`x1`) and bottom (`y1`) edges exclusive.
- **Inline `preview`**: Supported on `draw_stroke`, `apply_commands`, `set_layer`, `fill_layer`, `bucket_fill`, `gradient`, `pen_stroke`, `pen_path`, `checkpoint`, `undo`, and `redo`.
  - Values: `"off"` (default), `"auto"` (changed area + margin, integer nearest-neighbor upscale 2×–8× up to `preview_size`), `"full"` (whole canvas), or an explicit `[x0, y0, x1, y1]` crop.
  - Pair with `preview_grid` (e.g., `100` for labeled grid lines every 100 px) and `preview_size`.
- **Units**:
  - `0.0–1.0`: `set_layer.opacity`, `fill_layer.opacity`, `bucket_fill.opacity`, `gradient.opacity`, `compare_view.opacity`, and all brush proportion fields (`density`, `hardness`, `blending`, `dilution`, `persistence`, `min_size`, `min_density`, `sharpness`, `amplify`, `spacing`, `blur_pressure`, `shape.strength`, `texture.strength`).
  - Percentages: `set_paper.strength` (`0–100`), `shape.scale` / `texture.scale` (`10–500`), `set_layer_effect` `strength`/`threshold` (`0–100`).
  - Other: `details.*_sensitivity` (`0–200`, `100` linear), `details.pixel_opacity` (`0–255`), `PenStyle.hardness` on pen layers (`0–4` integer step, `4` = hardest; unlike raster `brush.hardness` which is `0.0–1.0`), `tip_angle` (clockwise degrees from `+X`), `symmetry.angle` (radians from `+X`).

---

## Tool Catalog by Category

### 1. Document, Canvas & History (10 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `new_document` | `width`, `height` | Create blank canvas (`background`, `transparent`). Replaces document; **cannot be undone** (opens new tab in attach mode). |
| `document_info` | — | Canvas size, paper color, DPI/unit, selection bounds, undo/redo state, recoverable count, and flat depth-first `layers` list (siblings bottom-to-top, `index: 0` = bottom). |
| `change_canvas` | `action` | `flip_horizontal`, `flip_vertical`, `rotate_cw`, `rotate_ccw`, `trim`, `resize` (`width`, `height`, `anchor`, `unit`, `dpi`), `extend` (`left`/`top`/`right`/`bottom`), `resample` (`mode`: `nearest`/`bilinear`/`bicubic`/`lanczos2`/`lanczos3`), `set_print` (`dpi`, `dpi_unit`: `ppi`/`ppcm`, `unit`: `pixels`/`inch`/`cm`/`mm`), `set_effect_color` (`normal`/`vivid`/`deep`/`multiply`/`ver1`). |
| `apply_commands` | `commands` | Run a batch of commands as one undo step by default (`undo: "group" \| "each"`, `on_error: "keep" \| "rollback"`, `dry_run: true`, `brushes: {...}`, `preview`). |
| `undo` | — | Undo `steps` changes (`scope: "batch" \| "step"`, `preview`). Attach mode stops before user steps. |
| `redo` | — | Redo `steps` changes (`scope: "batch" \| "step"`, `preview`). |
| `checkpoint` | `action` | `save` (`name`), `list` (includes auto checkpoints every 5 min: `auto-1`…), `restore` (`name`, uses undo history when possible else replaces doc), `delete` (`name`). In-process only. |
| `recover_session` | — | Standalone crash recovery from `%LOCALAPPDATA%\sumi\history\mcp\`. Omit `session_id` to list; pass `session_id` to restore canvas + undo history (not undoable). |
| `get_canvas` | — | Return flattened PNG (`max_size`, `region: [x0,y0,x1,y1]`, `grid`, `layers: [ids]` to solo without changing visibility). |
| `pick_color` | `x`, `y` | Sample flattened canvas, specific `layer`, or `reference: true`. Returns `color`, `rgba`, `pixel_pen_color`, `pixel_pen_opacity`. |

### 2. Layers, Folders, Masks & Effects (16 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `add_layer` | — | Add empty raster layer (`name`, `above`, `parent`). Returns `id`. |
| `add_folder` | — | Add folder (`name`, `above`, `parent`, `pass_through`). Normal folders isolate blending; `pass_through` blends children directly onto layers below. |
| `delete_layer` | `layer` | Delete layer or folder and all its children. |
| `set_layer` | `layer` | Update `name`, `opacity` (`0–1`), `visible`, `blend`, `clipping`, `pass_through` (folders), `locks` (`{alpha, paint, position, all}`), `selection_source`, `preview`. |
| `duplicate_layer` | `layer` | Duplicate a layer or entire folder directly above the original. |
| `move_layer` | `layer` | Reorder or reparent (`parent`, `index`, `to: "top" \| "bottom"`, `above`, `below`). |
| `group_layers` | `layers` | Group sibling layer IDs into a new folder (`name`), preserving order. |
| `ungroup` | `folder` | Dissolve folder, keeping children in place (drops folder opacity/blend/mask). |
| `merge_folder` | `folder` | Rasterize visible contents of a folder into one pixel layer keeping folder metadata/mask. |
| `merge_layers` | `mode` | `down` (`layer`), `transfer_down` (`layer`, keeps upper emptied), `visible`, `flatten`. Refuses merging non-raster layers (vector/shape/text/rulers). |
| `layer_mask` | `layer`, `action` | `add` (`init: "reveal_all" \| "hide_all" \| "from_selection"`), `delete`, `apply` (raster only), `invert`, `enable`, `disable`. |
| `get_layer_mask` | `layer` | Read layer mask as grayscale PNG (`max_size`) + enabled state. |
| `set_paper` | `layer` | Apply paper texture (`name` from `list_assets(kind="paper")`, `scale: 10–500`, `strength: 0–100`, `apply_to_lines`). Omit `name` to remove. |
| `set_layer_effect` | `layer`, `effect` | Raster special effect (one per layer): `"water_fringe"` (`width: 1–15`, `strength: 0–100`), `"binary_color"` (`threshold: 0–100`), or `"none"`. |
| `rasterize_layer` | `layer` | Convert pen, shape, or text layer into a normal raster layer. |
| `place_image` | — | Paste BMP/TGA/PNG/JPEG (`path` or `png_base64`) onto a new raster layer at `(x, y)` (`name`, `above`). |

### 3. Raster Painting, Fills & Filters (11 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `draw_stroke` | `layer`, `points` | Paint stroke with `brush`, optional `brushes` map, `stabilizer` (`0..15` or `"S-1".."S-7"`), `symmetry`, `target: "pixels" \| "mask" \| "selection"`, `preview`. |
| `fill_layer` | `layer`, `color` | Fill entire layer or selection (`opacity`, `target: "pixels" \| "mask"`, `preview`). |
| `bucket_fill` | `layer`, `x`, `y`, `color` | Flood fill (`mode: "connected" \| "enclosed" \| "all_similar"`, `source: "flattened" \| "marked"` or `sample_layer` / `merged`, `tolerance`, `gap`, `expand`, `omissions`, `antialias`, `ignore_filled`, `opacity`, `preview`). |
| `gradient` | `layer`, `from`, `to`, `start` | Linear gradient (`end` omitted = fade to transparent; `reverse`, `s_curve`, `opacity`, `preview`). |
| `clear_layer` | `layer` | Clear layer/selection pixels (`target: "pixels" \| "mask"`; on mask restores visibility). |
| `outline` | `layer`, `color`, `width` | Layer stroke along opaque alpha ≥ 0.5 (`position: "inside" \| "center" \| "outside"`, `canvas_border`). |
| `adjust_hue_saturation` | `layer` | Adjust `hue`, `saturation`, `lightness`, `colorize` (preserves alpha). |
| `adjust_brightness_contrast` | `layer` | Adjust `brightness`, `contrast`, `saturation` (preserves alpha). |
| `gaussian_blur` | `layer` | Gaussian blur (`radius: 0.1–1000`, `sample_outside`). Feather selections first to avoid seams. |
| `luminance_to_opacity` | `layer` | Turn white background transparent and preserve dark lines as black alpha. |
| `flip_rotate_layer` | `layer`, `action` | `flip_horizontal`, `flip_vertical`, `rotate_cw`, `rotate_ccw` (selection-aware). |

### 4. Vector Linework, Shapes & Text (11 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `add_pen_layer` | — | Create editable SAI vector linework layer (`name`, `above`, `parent`). |
| `pen_stroke` | `layer`, `points` | Fit pressure points into smooth vector curve (`curve: "normal" \| "bezier" \| "ver1"`, `tolerance`, `style`, `symmetry`, `preview`). |
| `pen_path` | `layer`, `nodes` | Create curve/polyline from nodes (`sharp`, `pressure`, `handle_in`/`handle_out`, `closed`, `curve`, `style`, `symmetry`, `preview`). |
| `get_pen_paths` | `layer` | Inspect vector paths, native node IDs, pressure points, and bounds of a pen or shape layer. |
| `edit_pen_paths` | `layer`, `action` | `delete`, `erase` (`points`, `radius`, `extent: "touched" \| "intersection" \| "whole"`, `scope: "current" \| "group" \| "all"`, `intersection_source`), `style` (`color`, `size`, `density`, `hardness`, `binary`), `move` (`dx`, `dy`), `set_nodes`, `pressure` (`edit`: `set`/`insert`/`move`/`delete` on `width`/`density`), `geometry` (`edit` for duplicate/connect/transform/anchors/handles). |
| `add_shape_layer` | — | Create filled vector shape layer (`name`, `above`, `parent`). |
| `add_figure` | `layer`, `rect` | Add filled `rectangle`, `ellipse`, or `triangle` (`kind`, `color`) to a shape layer. |
| `add_text` | `text`, `x`, `y` | Add editable text layer (`font`, `size`, `color`, `bold`, `italic`, `vertical`, `name`, `above`, `parent`). |
| `set_text` | `layer` | Edit text content, styling, `runs` (rich styled spans), `vertical`, `hinted`, `x`, `y`. |
| `get_text` | `layer` | Read text runs, font properties, transform matrix, and bounds. |
| `list_fonts` | — | List installed system fonts usable in `add_text` / `set_text`. |

### 5. Selections, Transforms & Rulers (13 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `select` | `shape` | `rect`, `ellipse`, `polygon`, `wand`, `layer_opacity`, `all`; `combine: "replace" \| "add" \| "subtract" \| "intersect"`. |
| `modify_selection` | `action` | `deselect`, `invert`, `grow` (`pixels: 1–100`), `shrink` (`pixels: 1–100`), `feather` (`radius: 0.1–100`). |
| `get_selection` | — | Return selection bounds and optional grayscale mask (`image: true`, `max_size`). |
| `move_pixels` | `layer`, `dx`, `dy` | Integer pixel nudge (selection-aware on raster layers). |
| `transform_layer` | `layer` | Scale, rotate (CW degrees), translate around `center`, or raw `matrix` (`mode`, `keep_line_width`, `nodes` for vector). Max 8192×8192. |
| `warp_layer` | `layer`, `corners` | 4-corner free deform (`perspective: 0` bilinear, `1` true perspective, `source_rect`, `mode`). |
| `grid_warp_layer` | `layer`, `cols`, `rows`, `nodes` | Lattice/mesh warp (`kind: "lattice" \| "mesh"`, `blend`, `source_rect`, `mode`). |
| `add_symmetry_ruler` | — | Create & activate symmetry ruler (`center`, `angle`, `divisions`, `mirror`, `pixel_boundary`). |
| `set_symmetry_ruler` | `layer` | Update an existing symmetry ruler's parameters. |
| `add_perspective_ruler` | `points` | Create & activate 1-, 2-, or 3-point perspective ruler (`controls`, `origin`, `angle`, `detect`, `fixed`). |
| `set_perspective_ruler` | `layer` | Update perspective ruler controls, pose, detection, locks, or `reset`. |
| `add_perspective_grid` | `points` | Add 2- or 3-point perspective grid (`corners`, `divisions`, `snap: "none" \| "lines" \| "knots"`). |
| `set_perspective_grid` | `layer` | Adjust perspective grid corners, divisions, `depth_distance`/`depth_ratio`, `snap`, `move`, `surface`, `ruler_plane`. |

### 6. Presets, Materials, Scratch Pad & Reference (10 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `list_brush_presets` | — | List 6 built-in presets + user `saved` presets with full JSON parameters. |
| `save_brush_preset` | `name` | Persist a tuned brush across sessions (`brush`, `use`). Omit `brush` to delete. |
| `preview_brush` | `brushes` | Render 1–3 brushes side by side on disposable cards (`background`, `bands`, `max_size`) without modifying document/history. |
| `preview_paper` | `name` | Render one paper texture at 1:1 across multiple `strengths` (`color`, `scale`). |
| `list_assets` | `kind` | List local/bundled assets by `kind`: `"paper"`, `"texture"`, `"shape"` (blotmap), `"brush_shape"` (picture tip), `"bristle"`, `"scatter"`. |
| `create_asset_from_layer` | `layer`, `kind`, `name` | Save a layer or selection as a reusable BMP asset in `%APPDATA%\sumi\assets\`. |
| `scratch_paint` | — | Paint/mix colors on separate scratch pad (`strokes`, `clear`, `size`, `background`, `max_size`). Returns pad PNG. |
| `scratch_pick` | `points` | Sample `[[x, y], ...]` colors from scratch pad; returns `{"colors": ["#rrggbb", ...]}`. |
| `set_reference` | — | Load non-exported reference image (`path`, `png_base64`, `window`, `x`, `y`, `scale`, `clear`). |
| `compare_view` | — | Compare canvas vs reference (`mode: "side_by_side" \| "overlay" \| "reference"`, `opacity`, `region`, `layers`, `grid`, `max_size`). |

### 7. File I/O & Export (6 tools)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `open_file` | `path` | Open `.sai2`, `.sai` (Ver.1 layout readable by SAI 2), `.psd`, `.psb`, `.bmp`, `.tga`. Replaces canvas (not undoable; new tab in attach mode). Inspect `warnings`. |
| `save_file` | `path` | Save `.sai2` (full fidelity) or `.psd`/`.psb` (8-bit; rasterizes vector/text, drops layer effects). For `.sai2`, pass `verify: true` to read back and compare. |
| `export_png` | `path` | Export flattened full-resolution PNG. |
| `export_jpeg` | `path` | Export flattened baseline JPEG (`quality: 1–100` default 90, `subsampling: "4:4:4" \| "4:2:0"`). |
| `export_bmp` | `path` | Export 24-bit or 32-bit BMP preserving print DPI (`alpha`). |
| `export_tga` | `path` | Export uncompressed 24-bit or 32-bit TGA (`alpha`). |

### 8. Attach-Mode Window Tools (3 tools, `--attach` only)

| Tool | Required Args | Purpose & Notes |
| --- | --- | --- |
| `window_state` | — | Read foreground/background colors, current tool, all tool slots & brush params, swatches, reference image, and scratch pad size. |
| `set_window_colors` | — | Set GUI `foreground` and/or `background` (`#rrggbb`). |
| `set_window_swatches` | `cells` | Update swatch slots `[{index, color}]` (`color: null` clears; out-of-range rejects batch). |

---

## All 34 Layer & Effect-Pen Blend Modes

Use exact snake_case strings in `set_layer.blend` and `brush.blend` (for `effect_pen`):

- **Standard**: `normal`, `multiply`, `screen`, `overlay`, `darken`, `lighten`
- **Dodge / Burn / Contrast**: `color_dodge`, `color_burn`, `linear_dodge`, `linear_burn`, `hard_light`, `soft_light`, `vivid_light`, `linear_light`, `pin_light`, `hard_mix`, `darker_color`, `lighter_color`
- **Arithmetic / Difference**: `difference`, `exclusion`, `subtract`, `divide`, `ts_hard_mix`, `ts_difference`
- **SAI Signature Modes**: `shine` (发光), `shade` (阴影), `shade_shine` (阴暗/发光), `burn` (加深), `dodge` (减淡), `burn_dodge` (加深/减淡)
- **Component**: `hue`, `saturation`, `color`, `luminosity`

---

## `apply_commands` Quick Op Reference

Most standalone tools map to a matching `op` inside `apply_commands.commands`:

- **Document / Canvas**: `set_canvas_background`, `set_effect_color`, `flip_canvas`, `rotate_canvas_90`, `trim_canvas`, `set_canvas_print`, `resize_canvas`, `extend_canvas`, `resample_canvas`
- **Layers / Folders**: `add_layer`, `add_folder`, `delete_layer`, `set_layer`, `duplicate_layer`, `move_layer`, `group_layers`, `ungroup`, `merge_folder`, `merge_down`, `merge_clipping_group`, `merge_visible`, `flatten`, `paste_image`, `rasterize_layer`
- **Raster Painting & Filters**: `stroke`, `fill`, `bucket_fill`, `gradient`, `clear`, `outline`, `set_paper`, `set_layer_effect`, `adjust_hue_saturation`, `adjust_brightness_contrast`, `gaussian_blur`, `luminance_to_opacity`
- **Masks**: `add_mask`, `delete_mask`, `apply_mask`, `invert_mask`, `set_mask_enabled`
- **Selections**: `select_rect`, `select_ellipse`, `select_polygon`, `select_wand`, `select_all`, `deselect`, `invert_selection`, `grow_selection`, `shrink_selection`, `feather_selection`, `select_from_layer_opacity`
- **Transforms**: `move_pixels`, `transform_layer`, `warp_layer`, `grid_warp_layer`, `flip_layer`, `rotate_layer_90`
- **Vector / Text / Rulers**: `add_pen_layer`, `pen_stroke`, `pen_path`, `delete_pen_paths`, `erase_pen_lines`, `erase_pen_layers`, `set_pen_style`, `edit_pen_pressure`, `set_pen_path`, `move_pen_paths`, `edit_pen_geometry`, `add_shape_layer`, `add_figure`, `add_figure_path`, `add_text_layer`, `set_text`, `add_grid_layer`, `set_grid`, `add_perspective_ruler_layer`, `set_perspective_ruler`, `add_symmetry_ruler_layer`, `set_symmetry_ruler`, `materialize_symmetry`

---

## `.sai2` Round-Trip Verification (`save_file(..., verify=true)`)

When `verify: true` is passed on a `.sai2` save, `sumi` reads the saved file back without altering the active document or undo stack and returns a `verification` report:

- `within_1_native_level` (`bool`): `true` when all layer metadata matches and every layer, mask, and composite channel differs by at most 1 level in 15-bit premultiplied native precision (`0..32768`).
- `mismatched_layers` (`[id, ...]`): IDs of any layers with a detected difference (even 1 native level).
- `layers[].pixels` & `composite`: Max channel diff, differing pixel count, and bounds `[x0, y0, x1, y1]` for both `native_15` (`0–32768`) and `display_8` (`0–255`).
- `verification.error`: Present if the file wrote successfully but read-back failed (the saved `path` is still returned).
