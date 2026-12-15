---
name: sai-painting
description: >-
  Use when the user wants to paint in a SAI or SAI 2 style workflow using the
  sumi MCP server—creating canvases, drawing strokes, managing layers, or
  opening/saving .sai2 files. Don't use for general image generation via cloud APIs.
---

# SAI Painting with `sumi` MCP

Paint, ink, shade, and edit layered artwork in a PaintTool SAI / SAI 2 workflow using the local `sumi` MCP server (`sumi-mcp.exe`, 77 standalone tools + 3 live-window attach tools).

Do **not** use cloud image-generation APIs when this skill is active—build the picture directly on the `sumi` canvas with layers, vector pen paths, brushes, selections, and `.sai2` persistence.

## Session Startup & Safety Rules

1. **Inspect state first**: Call `document_info` before mutating anything.
   - In **standalone mode**, if `recoverable > 0`, ask before discarding or call `recover_session` to list interrupted canvases.
   - In **attach mode** (`--attach`), also call `window_state` to inspect the user's open document, active tool, foreground/background colors, and swatches.
2. **Guard non-undoable operations**:
   - `new_document`, `open_file`, and `recover_session(session_id=...)` replace the document and **cannot be undone** in standalone mode (in attach mode they open a new tab). Confirm before replacing unsaved work.
   - Call `checkpoint(action="save", name="...")` before risky passes (merges, transforms, experimental lighting, filters) so you can `checkpoint(action="restore", name="...")` cleanly.
   - Use `apply_commands(..., dry_run=true, preview="auto")` to test complex edits or filter/selection combinations without modifying the canvas.
3. **Never paint blind—work in focused passes and look between them**:
   - Scope each `apply_commands` batch to **one visual part** (e.g., construction sketch, sky wash, jawline, one hair cluster, one eye, one lighting pass)—never batch an entire finished painting in one call.
   - Pass `preview: "auto"` (and optional `preview_grid: 100`) on drawing calls, or call `get_canvas(region=[x0, y0, x1, y1], grid=100)` after each pass. Fix proportion, edge, or value errors before advancing.
   - If working from a reference image, register it with `set_reference`, sample colors with `pick_color(x, y, reference=true)`, and verify alignment with `compare_view(mode="side_by_side" | "overlay", region=...)`.

## Core SAI / SAI 2 Painting Workflow

Follow a disciplined layered progression rather than painting everything onto one flat surface (unless intentionally doing wet-on-wet impasto on a toned ground):

1. **Canvas & Guides**
   - Create a canvas with `new_document(width, height, background)` or open existing work with `open_file(path)` (check `warnings` and call `document_info` + `get_canvas`).
   - Add structural guides when helpful: `add_symmetry_ruler` (portraits/props), `add_perspective_ruler` or `add_perspective_grid` (architecture/environments). Guides never export into final images.
2. **Construction Sketch**
   - Create a dedicated `Sketch` raster layer at reduced opacity (`opacity: 0.35–0.5`, e.g., blue-gray `#4a6fa5` pencil) so proportions, camera pitch, and hand volumes are verified with `get_canvas` before committing ink or paint.
   - For figures and hands, consult [references/anatomy-and-poses.md](references/anatomy-and-poses.md) and [references/hands-and-grips.md](references/hands-and-grips.md), or generate a ready-to-apply mannequin/hand scaffold with [scripts/pose_blueprint.py](scripts/pose_blueprint.py) (supports `eye` / `high` / `low` camera pitch and `--box` placement).
   - If a local line-art reference library is available, query poses/hands/38-angle turnarounds via [scripts/lineart_ref.py](scripts/lineart_ref.py) (`search` for `set_reference` + `compare_view`, or `vectorize` to extract clean single-centerline construction/pen paths).
   - Hide (`visible: false`) or delete the sketch layer before final export.
3. **Line Art (Vector Pen Layer or Raster Ink)**
   - For crisp, tapered SAI-style line art, prefer `add_pen_layer` with `pen_path` or `pen_stroke` (`curve: "normal" | "bezier" | "ver1"`). Scale base pen `size` by canvas height `H` (`~1.5–2.2 px / 1000 px H` for full figures, `~3.2 px / 1000 px H` for close-up hands), and modulate per-node `pressure`: `1.15–1.45` on foreground overlaps/occlusion T-junctions, `0.9–1.15` on outer silhouettes, `0.35–0.6` on interior folds/creases, and `0.15–0.25` at tapered tips.
   - Refine lines non-destructively with `edit_pen_paths` (`action: "pressure"`, `"geometry"`, `"style"`, `"erase"` with `extent: "intersection"` to trim overhangs cleanly).
   - If working from white-background scanned line art, import with `place_image` and run `luminance_to_opacity` to isolate transparent lines.
4. **Flats & Layer Stack Organization**
   - `document_info.layers` is ordered depth-first, siblings **bottom-to-top** (`index: 0` is bottom). Group major regions with `add_folder` / `group_layers`.
   - For cel/anime flats under line art: mark the line-art layer with `set_layer(layer=..., selection_source=true)`, then run `bucket_fill(layer=flat_id, x=..., y=..., color=..., source="marked", gap=..., expand=1)` on a flat layer beneath it.
   - For painterly work: lay a toned ground (`fill_layer` or broad wash) so mixing brushes have pigment underneath to blend with.
5. **Shading, Color Variation & Lighting**
   - Clip shading layers directly to base layers using `set_layer(layer=..., clipping=true)` inside the **same folder**.
   - Use SAI blend modes deliberately: `multiply` / `shade` for shadows, `overlay` / `soft_light` for color richness, `screen` / `shine` / `linear_dodge` / `shade_shine` for rim light and eye highlights.
   - Use `locks: {"alpha": true}` (Preserve Opacity) to tint line art or paint interior gradients without crossing silhouettes.
   - Use `layer_mask` + `target: "mask"` for non-destructive soft transitions or hiding edges (white reveals, black hides; eraser reveals).
6. **Visual QA, `.sai2` Save & Export**
   - Hide sketch/guide layers and run `modify_selection(action="deselect")` if a selection is active.
   - Inspect both full-canvas `get_canvas` and zoomed `region` crops of focal points (eyes, line junctions, silhouettes, lighting transitions).
   - Save the layered master as `.sai2` with round-trip verification:
     `save_file(path=".../artwork.sai2", verify=true)` — inspect `verification.within_1_native_level` and `verification.mismatched_layers`.
   - Export delivery files with `export_png`, `export_jpeg`, `export_bmp`, or `export_tga`. Remember `.psd`/`.psb` is 8-bit, rasterizes pen/shape/text layers, and drops layer effects—always keep `.sai2` as the master file.

## Critical `sumi` Engine Rules & Gotchas

- **Parameter units (do not mix them up)**:
  - `0.0–1.0` fractions: `set_layer.opacity`, all brush ratios (`density`, `hardness`, `blending`, `dilution`, `persistence`, `min_size`, `min_density`, `sharpness`, `amplify`, `spacing`, `blur_pressure`, `shape.strength`, `texture.strength`, `details.image_density`, `details.blur_width`, `details.scratch_pressure`, `scatter.*` jitter/spacing/scaling).
  - Percentages: `set_paper.strength` (`0–100`), `shape.scale` / `texture.scale` (`10–500`), `set_layer_effect` `strength`/`threshold` (`0–100`).
  - Special scales: `details.*_sensitivity` (`0–200`, `100` linear), `details.pixel_opacity` (`0–255`), `PenStyle.hardness` on pen layers (`0–4` integer step, `4` = hardest; unlike raster `brush.hardness` which is `0.0–1.0`), `tip_angle` (clockwise degrees from `+X`), `symmetry.angle` (radians from `+X`).
- **Paths over dots**: A single-point stroke leaves only a faint dab. Draw multi-point paths with pressure envelopes (`[{"x":..., "y":..., "pressure":...}, ...]`) and subtle organic variation.
- **Mixing brushes (`brush`, `watercolor`, `marker`)**:
  - They mix only with paint on the **same layer**. High `dilution` over transparency paints faintly.
  - When `blend_by_pressure: true` (default), strokes with `pressure <= blur_pressure` (default `0.5`, `0` for marker) **only smear and lay zero new color**. Set `blend_by_pressure: false` or keep pressure above `blur_pressure` when laying color.
- **Layer-type restrictions**:
  - Folders have no pixels—paint on child layers or on the folder's mask (`target: "mask"`).
  - Pen, shape, and text layers reject raster brushes, fills, and filters; use their dedicated tools or `rasterize_layer` first.
  - `blur` and `smudge` are refused on `target: "mask"`; `scatter` on mask/selection degrades to round dots.
- **Selections persist until cleared**: Active selections clip all subsequent `draw_stroke`, `fill_layer`, `clear_layer`, `bucket_fill`, filters, and pixel transforms. Always call `modify_selection(action="deselect")` when finished.
- **Efficient batching & reusable brushes**:
  - In `apply_commands`, define reusable brushes in the top-level `brushes` map and invoke them with `{"base": "name", "color": "#...", "size": ...}` (sibling fields override; nested objects replace whole).
  - Persist tuned brushes with `save_brush_preset`, inspect built-ins with `list_brush_presets`, list installed materials dynamically with `list_assets(kind=...)`, and test unfamiliar brushes via `preview_brush` or `scratch_paint` before touching the canvas.
- **Attach mode (`--attach`)**:
  - Requires `sumi.exe` running with **Others → Allow AI Connections (MCP)** enabled (user-private Windows named pipe; never falls back to standalone if no window is listening).
  - Up to 4 clients may connect; each `apply_commands` batch is one undo step (`Ctrl+Alt+Z` / `Ctrl+Alt+Y` in the window), and AI undo stops before user steps.

## Detailed References & Helper Scripts

Load these references on demand rather than keeping everything in context:

- **Full MCP tool catalog, `apply_commands` ops, 34 blend modes & verification fields**: [references/mcp-tools-reference.md](references/mcp-tools-reference.md)
- **Brush tools, `BrushInput` parameters, built-in presets, textures/bristles/effects & scratch pad**: [references/brushes-and-materials.md](references/brushes-and-materials.md)
- **Step-by-step SAI / SAI 2 painting recipes (anime cel-shading, painterly landscape, vector inking, editing `.sai2` & live attach)**: [references/sai-workflows.md](references/sai-workflows.md)
- **Figure anatomy, measured line-weight ladder, 38-angle camera perspective, locomotion/combat/weapon ergonomics & folds**: [references/anatomy-and-poses.md](references/anatomy-and-poses.md)
- **Hand proportions, curved knuckle arch, 5 grip archetypes, paired-hand occlusion & `sumi` hand-inking checklist**: [references/hands-and-grips.md](references/hands-and-grips.md)
- **Distilled pose/hand corpus metadata & 38-angle decoder**: [references/lineart-atlas-index.json](references/lineart-atlas-index.json)
- **Zero-dependency parametric figure/hand scaffold generator**: [scripts/pose_blueprint.py](scripts/pose_blueprint.py) (`python scripts/pose_blueprint.py --list`)
- **Optional local reference lookup & single-centerline OpenCV vectorizer**: [scripts/lineart_ref.py](scripts/lineart_ref.py) (`catalog` / `search` / `vectorize`)
