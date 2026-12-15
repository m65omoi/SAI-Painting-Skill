# `sumi` Brushes, Presets & Materials Guide

How to configure brushes, mix colors, apply textures/bristles/paper, and test settings safely in `sumi`.

## All 13 Brush Tools (`brush.tool`)

| `tool` | Behavior | Best Used For |
| --- | --- | --- |
| `pencil` | Plain non-mixing paint (default). One pass reaches `density`; overlapping within a stroke darkens further. | Sketching, clean raster line art, crisp flat blocking, glazing (`density: 0.2–0.3`). |
| `airbrush` | Soft plain non-mixing paint (default 50 px, `hardness: 0`). | Atmospheric glow, soft blush, gentle shadow gradients, rim-light halos. |
| `brush` | Mixing brush (`blending`, `dilution`, `persistence`). Picks up and blends with existing paint on the **same layer**. | Oil/gouache impasto, painterly modeling, painterly hair and cloth folds. |
| `watercolor` | Wet mixing brush (`blending`, `dilution`, `persistence`, `ver1_density: true`, `amplify: 0.5`); also blurs below `blur_pressure`. | Soft painterly washes, anime skin shading, smooth color transitions. |
| `marker` | Flat translucent mixing brush (`blur_pressure: 0`, `ver1_density: true`, `amplify: 0.5`). | Copic-style marker rendering, translucent overlapping bands. |
| `eraser` | Removes alpha on raster layers; **reveals** visibility when `target: "mask"`; removes from selection when `target: "selection"`. | Sculpting silhouettes, carving highlights, mask/selection cleanup. |
| `blur` | Softens existing paint (`density` = effect strength, default 50 px, `density: 1.0`). Refused on masks. | Softening shadow terminations and out-of-focus background edges. |
| `smudge` | Drags existing paint (`density` = strength, default 50 px, `density: 0.9`; enable `details.smudge_coloring` to mix in foreground color). Refused on masks. | Feathering hair tips, painterly edge pulls, soft blending. |
| `binary` | Hard aliased 1-bit edge painting (no antialiasing). | Crisp pixel-accurate fills, hard mask edges, manga screentone prep. |
| `pixel_pen` | Pixel-art brush with explicit source alpha via `details.pixel_opacity` (`0–255`, distinct from coverage). Use `pick_color(layer=...)` and feed `pixel_pen_color` + `pixel_pen_opacity`. | Pixel art and crisp low-res sprites. |
| `binary_eraser` | Hard aliased eraser (no antialiasing). | Pixel-art cleanup and hard edge carving. |
| `scatter` | Strews copies of a scatter asset (`scatter.shape`, default `"星"`). On mask/selection degrades to round dots. | Foliage clusters, stars, sparkles, particles, snow/petals. |
| `effect_pen` | Lays strokes using a layer-like `brush.blend` mode (`multiply`, `screen`, `overlay`, `shine`, etc.) directly on one layer. | Quick localized shadow or glow strokes without creating extra layers. |

---

## Core `BrushInput` Parameters

All proportion parameters are **`0.0–1.0`** (divide SAI UI percentages by 100). Omitted fields inherit from `base` (if given) or from the selected `tool`'s factory defaults. Passing `{}` gives a 1 px black pencil.

| Field | Range / Type | Meaning |
| --- | --- | --- |
| `base` | `string` | Name from the call's `brushes` map (checked first) or saved presets (`save_brush_preset`). Sibling fields override; nested objects replace as a whole. |
| `tool` | `ToolKind` | One of the 13 tools above. |
| `color` | `"#rrggbb"` | Foreground paint color (default `#000000`). Ignored by `eraser`, `blur`, `smudge`. |
| `size` | `0.1–5000` | Full-pressure brush diameter in pixels. |
| `density` | `0.0–1.0` | Stroke opacity / effect strength at full pressure. |
| `hardness` | `0.0–1.0` | Edge softness. SAI's 5 standard steps: `0` (softest), `0.5`, `0.75`, `0.9`, `1.0` (hardest antialiased). |
| `sharpness` | `0.0–1.0` | Narrows antialiased fringe on thin brushes (default `0.5` for pencil/airbrush/brush/eraser/blur/effect_pen). |
| `size_by_pressure` | `bool` | Scale diameter by point `pressure`. |
| `min_size` | `0.0–1.0` | Diameter fraction at zero pressure (when `size_by_pressure: true`). |
| `density_by_pressure` | `bool` | Scale density by point `pressure`. |
| `min_density` | `0.0–1.0` | Density fraction at zero pressure (when `density_by_pressure: true`). |
| `spacing` | `0.0–2.0` | Dab spacing as fraction of diameter (`0` = SAI default rule; `> 1.0` produces stipple/dotted trails). |
| `blending` | `0.0–1.0` | *(Mixing tools)* How much existing canvas color mixes into the brush. |
| `dilution` | `0.0–1.0` | *(Mixing tools)* How much canvas transparency is picked up (high values paint faintly over blank layers). |
| `persistence` | `0.0–1.0` | *(Mixing tools)* How far picked-up canvas color is dragged along the stroke. |
| `blend_by_pressure` | `bool` | *(Mixing tools, default `true`)* When `true`, points with `pressure <= blur_pressure` smear only and add **no new color**. |
| `blur_pressure` | `0.0–1.0` | *(Mixing tools)* Smear-only pressure threshold (default `0.5`, marker `0.0`). |
| `amplify` | `0.0–1.0` | SAI "Amplify Density" (default `0.5` for watercolor/marker). |
| `ver1_density` | `bool` | SAI "Ver1 Prs Spec." (`pressure^1.2` dab scaling; on for watercolor/marker). |
| `blend` | `BlendMode` | *(Only `effect_pen`)* Blend mode applied by the stroke. |

### Stroke Point & Input Smoothing

- Each point in `points`: `{"x": number, "y": number, "pressure": 0..1, "tip_angle": degrees_cw_from_+X}` (`pressure` defaults to `1`, `tip_angle` is optional).
- `stabilizer` on `draw_stroke`: `0..15` or `"S-1".."S-7"` smooths stroke samples; `details.curve_interpolation: true` interpolates a SAI cubic spline through points (disabled when `stabilizer: 0`).
- **Organic stroke rule**: Always pass ≥ 3 points for medium/long strokes with a natural pressure curve (e.g. `0.25 → 0.95 → 0.30` for tapered ink, or `0.65 → 1.0 → 0.70` for painterly strokes) and slight hand wobble on straight lines.

---

## Built-In & Custom Brush Presets

Call `list_brush_presets` to inspect the 6 built-in asset-free presets and any saved user presets:

| Built-In Name | Tool & Key Settings | Use Case |
| --- | --- | --- |
| `铺色` (Flat Color) | `pencil`, `size: 48`, `density: 1.0`, `hardness: 1.0`, fixed width | Clean opaque flat blocking with crisp edges. |
| `厚涂` (Impasto) | `brush`, `size: 56`, `density: 1.0`, `hardness: 1.0`, `blending: 0`, `size_by_pressure: true`, `min_size: 0.15` | Opaque coverage over existing paint with pressure-controlled width. |
| `柔和混色` (Soft Blend) | `watercolor`, `size: 56`, `density: 0.8`, `hardness: 0.5`, `blending: 1.0`, `dilution: 1.0`, `persistence: 0.75` | Softening transitions between existing colors on the same layer (paints nothing on empty alpha). |
| `点彩` (Stipple) | `pencil`, `size: 24`, `density: 0.65`, `hardness: 0.9`, `spacing: 1.1` | Dotted trails, specular sparkles, stippled detail. |
| `细线` (Fine Line) | `pencil`, `size: 3`, `density: 1.0`, `hardness: 1.0`, `sharpness: 0.5`, `size_by_pressure: true` | Crisp tapered raster line art and fine contour accents. |
| `薄罩染` (Thin Glaze) | `pencil`, `size: 48`, `density: 0.22`, `hardness: 0.75`, `density_by_pressure: true` | Transparent glazing washes that build depth across overlapping passes. |

### Recommended Reusable `brushes` Map for `apply_commands`

Define a small palette of named brushes at the top of your `apply_commands` call so strokes stay compact and consistent:

```json
{
  "brushes": {
    "sketch": {
      "tool": "pencil", "size": 2.5, "color": "#4a6fa5", "density": 0.65,
      "hardness": 0.75, "size_by_pressure": true, "min_size": 0.4
    },
    "ink": {
      "tool": "pencil", "size": 3.0, "color": "#261e29", "density": 1.0,
      "hardness": 0.95, "sharpness": 0.5, "size_by_pressure": true, "min_size": 0.2
    },
    "oil": {
      "tool": "brush", "size": 20, "density": 1.0, "blending": 0.25,
      "dilution": 0.0, "persistence": 0.35, "hardness": 0.9,
      "size_by_pressure": true, "min_size": 0.35,
      "density_by_pressure": true, "min_density": 0.6, "blend_by_pressure": false
    },
    "wash": {
      "tool": "watercolor", "size": 55, "density": 0.45, "blending": 0.3,
      "dilution": 0.2, "persistence": 0.5, "hardness": 0.0,
      "size_by_pressure": true, "min_size": 0.5,
      "density_by_pressure": true, "min_density": 0.3, "blend_by_pressure": false
    },
    "glow": {
      "tool": "airbrush", "size": 100, "density": 0.35, "hardness": 0.0,
      "size_by_pressure": false, "density_by_pressure": true, "min_density": 0.2
    }
  }
}
```

Save frequently reused custom brushes across sessions with `save_brush_preset(name="...", brush={...}, use="...")`.

---

## Materials: Shapes, Bristles, Textures, Scatter & Paper

Always call `list_assets(kind=...)` before referencing an asset by name—installed assets include `sumi`'s bundled set plus any user-imported SAI 2 materials or `SUMI_SAI_ASSETS` folder.

Bundled assets (verified in v1.1.1):
- `paper`: `图画纸`, `水彩1`, `水彩2`, `画布`
- `texture`: `图像`, `图画纸`, `画布`
- `shape` (blotmap): `渗化`, `渗化和杂色`
- `brush_shape` (picture tip): `水彩洇染`
- `bristle`: `圆笔`, `平笔`, `平面`
- `scatter`: `星`

### Configuration Patterns

- **Blotmap edge (`shape`)**: `{"kind": "blot", "name": "渗化", "strength": 0.5, "scale": 100}` (`strength` `0–1`, `scale` `10–500`%).
- **Bristle brush (`shape`)**:
  ```json
  {
    "kind": "bristle", "name": "平笔", "strength": 0.8, "scale": 100,
    "bristle": { "hair_size": 0.5, "hair_min": 0.3, "randomize": 0.2, "direction": 1 }
  }
  ```
  (`direction`: `0` fixed, `1` follows stroke, `2` follows `tip_angle`).
- **Brush grain (`texture`)**: `{"name": "画布", "strength": 0.7, "scale": 100, "by_min_density": true}`. Omit `name` to bind to the layer's paper texture (`【图层纸张】`).
- **Scatter brush (`tool: "scatter"`)**: Set `scatter.shape` from `list_assets(kind="scatter")` (or combine `details.image_shape: true` with a `brush_shape` asset). Scatter `angle` / `angle_jitter` are in **radians**; `count` is `1–20`; `scattering`/`spacing`/`scaling`/`*_jitter` are fractions. Set `details.background` for two-tone `fg_bg_jitter`.
- **Layer Paper (`set_paper`)**: `set_paper(layer=id, name="水彩1", scale=100, strength=35, apply_to_lines=false)`. Test strengths first with `preview_paper(name="水彩1", color="#4a6fa5")`.
- **Layer Special Effects (`set_layer_effect`)**:
  - Watercolor fringe: `set_layer_effect(layer=id, effect="water_fringe", width=4, strength=45)` — creates darker pigment pooling along paint edges.
  - Binary posterization: `set_layer_effect(layer=id, effect="binary_color", threshold=50)`.

---

## Testing Brushes & Mixing Colors Without Touching the Canvas

1. **`preview_brush`**: Compare 1–3 candidate brushes side by side before painting (`brushes`, `background`, `bands: ["#2b4c7e", "#d9a05b", ...]`). Shows pressure taper (`0→1→0`), an S-curve, wet mixing across paint bands, and two-pass density build-up—plus inactive-setting warnings!
2. **`scratch_paint` + `scratch_pick`**: Use the scratch pad as a real painter's palette:
   - Lay two colors side by side with `pencil`, drag across the seam with `watercolor` or `brush`, inspect the returned pad PNG, and sample harmonized intermediate hex colors via `scratch_pick(points=[[x, y], ...])`.
   - In `--attach` mode, the scratch pad is shared live with the `sumi.exe` window's Scratch Pad panel.
