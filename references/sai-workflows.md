# SAI / SAI 2 Painting Workflows in `sumi`

Concrete, step-by-step recipes for the four most common painting tasks.

---

## Workflow 1: Anime / Cel-Shaded Character Illustration

Classic PaintTool SAI 2 anime stack: Sketch → Vector Pen Line Art → Flat Color Layers → Clipped Shadows & Rim Lights → Luminous Eyes → Final Polish.

### Recommended Layer Stack (Bottom to Top)

1. `Background` (raster) — soft gradient or muted backdrop so silhouettes read clearly.
2. `Flats` (folder, `pass_through: false`)
   - `Skin` (raster) + clipped `Skin_Shadow` (`clipping: true`, `blend: "multiply"`, `opacity: 0.75`) + clipped `Skin_Blush` (`clipping: true`, `blend: "normal"`).
   - `Eyes_Base` (raster) + clipped `Eyes_Iris_Shadow` (`multiply`) + clipped `Eyes_Glow` (`shine` or `linear_dodge`) + `Eyes_Highlights` (`normal`, crisp white/mint catchlights).
   - `Clothing` (raster) + clipped `Clothing_Shadow` (`multiply`) + clipped `Clothing_Highlight` (`screen` or `overlay`).
   - `Hair_Base` (raster) + clipped `Hair_Shadow` (`multiply`) + clipped `Hair_Ambient` (`screen`, bounced sky/rim tint) + clipped `Hair_Highlight` (`shine` or `shade_shine`).
3. `Lineart` (`add_pen_layer`, or raster layer above `Flats`) — crisp tapered ink; tint inner lines later by rasterizing or setting `locks: {"alpha": true}` on a raster copy.
4. `Atmosphere_Highlights` (raster, top) — final specular accents, stray lit hair strands, subtle `airbrush` bloom (`screen` / `shine`, low opacity).
5. `Sketch` (raster, `opacity: 0.4`, top while drawing) — hidden (`visible: false`) before final export.

### Execution Loop

1. **Setup**: `new_document(width=1200, height=1600, background="#f7f5f2")`. Optionally add `add_symmetry_ruler` for symmetrical front-view framing (disable via `set_layer(visible=false)` before asymmetric hair/lighting).
2. **Rough Construction**: Draw head oval, eyeline, jaw, neck, shoulders, and hair mass on `Sketch` with a blue-gray pencil (`#4a6fa5`). Check proportions with `get_canvas(grid=100)` before proceeding.
3. **Clean Vector Inking**: Create `Lineart` via `add_pen_layer`.
   - Ink major contours one region at a time (face contour → eyes/brows → bangs → outer hair → collar/clothing) using `pen_path` with `curve: "normal"` (or `"bezier"` for exact curves).
   - Taper line ends by setting start/end node `pressure: 0.15–0.25`, mid-line `0.7–0.9`, and dark occlusion junctions (bang V-notches, chin shadow, collar crease) up to `1.1–1.3`.
   - Trim crossing overhangs cleanly with `edit_pen_paths(action="erase", extent="intersection", scope="current")`.
   - Inspect zoomed crops (`get_canvas(region=...)`) to ensure enclosed areas have no unintended gaps.
4. **Fast Flat Coloring (SAI Selection-Source Trick)**:
   - Mark `Lineart` with `set_layer(layer=lineart_id, selection_source=true)`.
   - On each flat layer (`Skin`, `Clothing`, `Hair_Base`), fill enclosed regions with:
     `bucket_fill(layer=skin_id, x=..., y=..., color="#fce4d6", source="marked", gap=2, expand=1, tolerance=20)`.
   - Touch up tiny sharp corners (bang tips, collar V-corners) with a small hard `pencil` on the flat layer.
5. **Cel + Soft Shading**:
   - Create clipped shadow layers (`clipping: true`, `blend: "multiply"`). Shift shadow hues cooler/warmer rather than just darkening gray (e.g., warm peach/rose shadow on skin, cool violet-blue shadow on white shirts).
   - Block main shadow shapes with hard `pencil`/`brush`, then soften form turns with `watercolor` (`柔和混色` preset) or `blur`.
   - Paint hair cast shadow on the forehead on `Skin_Shadow` (underneath hair, never smearing on top of bang tips!).
6. **Eyes & Lighting Polish**:
   - Zoom tightly on the eyes (`get_canvas(region=[x0, y0, x1, y1])`). Layer upper-lid cast shadow (`multiply`), radial iris fibers, lower-crescent bounce light (`shine` / `screen`), and crisp multi-dot catchlights.
   - Tint line art in warm/skin areas by duplicating/rasterizing `Lineart`, setting `locks: {"alpha": true}`, and gently painting warm brown/maroon over facial lines and soft colored tints over hair tips.
7. **Final QA & Save**:
   - Hide `Sketch` and any rulers; call `modify_selection(action="deselect")`.
   - Inspect full view + 200% focal crops, then `save_file(path="...sai2", verify=true)` and `export_png`.

---

## Workflow 2: Painterly / Gouache / Oil Landscape

Inspired by `sumi`'s own stroke-by-stroke painting workflow (as demonstrated in `congyuemao/sumi`'s `scripts/paint_jiangnan.py`): fewer layers, real paint mixing on a toned ground, perspective discipline, and form-following brushwork.

### Key Principles

1. **Perspective First**:
   - Set up `add_perspective_ruler(points=1|2|3)` or `add_perspective_grid` (or compute exact 1-point/2-point projected screen coordinates).
   - Sketch major horizon, vanishing lines, architectural blocks, and focal silhouettes on a temporary `Sketch` layer (`opacity: 0.5`).
2. **Toned Ground Before Mixing Brushes**:
   - Name the base raster layer `Painting` and cover it with a mid-tone warm or cool ground (`fill_layer(layer=base, color="#b49c8c")`). Because `brush` and `watercolor` mix with existing pixels on the same layer, a toned ground ensures every brushstroke blends naturally instead of fading over raw transparency.
3. **Far-to-Near Painterly Blocking**:
   - Define a `brushes` map in `apply_commands`: e.g. `oil` (`tool: "brush"`, `blending: 0.25`, `dilution: 0.0`, `persistence: 0.35`, `hardness: 0.9`, `blend_by_pressure: false`), `wash` (`tool: "watercolor"`), `glow` (`tool: "airbrush"`), and `pen` (`tool: "pencil"`).
   - Paint back-to-front: sky gradient → distant haze & silhouettes → midground architecture/terrain → water & broken horizontal reflections (use `select(shape="polygon")` temporarily to mask water or behind-foreground boundaries, then `deselect`) → foreground focal elements.
   - Vary each stroke slightly in hue/value/length and lay strokes **along the surface's form direction** (horizontal for water ripples, angled along roof slopes, vertical for walls and trunks). Cut clean edges by hand with narrower strokes along silhouette boundaries.
4. **Separate Atmosphere & Light Layers**:
   - Keep `Glow` (`airbrush`, `screen`/`shine`), `Haze`, and final rim-light accents on separate layers above `Painting` so you can tune opacity (`set_layer`) and color balance (`adjust_hue_saturation`) non-destructively.
5. **Inspect Every Stage**:
   - Keep each `apply_commands` call to one architectural zone or atmospheric pass with `preview: "auto"`.
   - Hide `Sketch` at the end, inspect full + cropped regions, and save `.sai2` with `verify: true`.

---

## Workflow 3: Vector Inking & Scanned Line Art Cleanup

### Editing Vector Pen Paths

- List existing paths and native node IDs: `get_pen_paths(layer=pen_id)`.
- Adjust line-weight rhythm without redrawing:
  `edit_pen_paths(layer=pen_id, action="pressure", paths=[path_id], node=node_id, edit={"op": "set", "channel": "width", "value": 1.4})`.
- Change line color/thickness globally across a pen layer:
  `edit_pen_paths(layer=pen_id, action="style", paths=[...], color="#3b2834", size=2.8, hardness=4)`.
- Clean intersecting line junctions (SAI Eraser to Intersection):
  `edit_pen_paths(layer=pen_id, action="erase", points=[[x, y], ...], radius=6, extent="intersection", scope="current")`.

### Importing & Extracting Scanned / White-Background Line Art

1. Import scan: `place_image(path=".../scan.png", x=0, y=0, name="Scanned_Lineart")`.
2. Increase contrast if paper is gray: `adjust_brightness_contrast(layer=id, brightness=10, contrast=35)`.
3. Convert white paper to transparency: `luminance_to_opacity(layer=id)`.
4. Lock alpha (`set_layer(layer=id, locks={"alpha": true})`) to recolor the black lines to warm ink, then add flat-color layers underneath.

---

## Workflow 4: Editing Existing `.sai2` Files & Co-Painting (`--attach`)

### Opening & Modifying an Existing `.sai2` / `.psd`

1. Call `open_file(path=".../project.sai2")` — inspect `warnings` immediately (e.g., repaired IDs or unsupported foreign layer features).
2. Call `document_info()` to map the full layer tree (IDs, folders, clipping chains, masks, locks, visibility) and `get_canvas()` to view the current artwork.
3. Call `checkpoint(action="save", name="before_edits")` before changing anything.
4. **Prefer non-destructive edits**:
   - Respect locked layers (`locks.paint` / `locks.all`)—do not silently unlock user layers unless asked.
   - Add clipped adjustment/polish layers or paint on existing target layers only where requested.
   - For localized polish (fixing a gap, refining eyes, adding highlights), zoom into `get_canvas(region=[x0, y0, x1, y1], grid=50)` first so coordinates are exact to the pixel.
5. Save safely:
   - Use `save_file(path=".../project.sai2", verify=true)` (or save to a new `_polished.sai2` path if the user wants to keep the original intact).
   - Check `verification.within_1_native_level` before reporting success.

### Co-Painting Live in the `sumi.exe` Window (`--attach`)

1. Prerequisite: `sumi.exe` must be open with **Others → Allow AI Connections (MCP)** enabled, and the MCP server launched with `--attach` (or `SUMI_MCP_ATTACH=1`).
2. Start by calling `window_state()` alongside `document_info()` to inspect the user's open tab, active colors, swatches, and reference window.
3. Keep batches concise so the user can watch progress smoothly and press **Esc** / **Stop** or `Ctrl+Alt+Z` (undo whole AI batch) cleanly at any pause.
4. Remember `undo` / `redo` / `checkpoint(action="restore")` stop before the user's own strokes, and `new_document` / `open_file` open a separate tab instead of overwriting the user's open document.
5. Sync palette helpers cleanly when useful: `set_window_colors(foreground="#...", background="#...")` and `set_window_swatches(cells=[...])`.
