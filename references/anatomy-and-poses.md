# Figure Anatomy, Dynamic Poses & Line-Weight Grammar

Distilled from visual inspection and OpenCV stroke/framing analysis of 3,086 high-resolution anime/manga figure, action, hand, and 38-angle perspective line-art studies. Designed specifically to guide construction sketching (`Sketch` raster layer) and clean vector inking (`add_pen_layer` + `pen_path`) in `sumi`.

---

## 1. Measured Line-Weight & Framing Ladder (`sumi` Calibration)

Use canvas height `H` (in pixels) to choose exact `sumi` brush/pen `size` values instead of guessing. Measured across pure manga line-art references:

| Subject / Shot Type | Median Stroke (`px` per `1000 px` H) | Thin Detail (`p25`) | Outer / Overlap (`p90`) | Thick : Thin Ratio | Target Figure Occupancy |
| --- | --- | --- | --- | --- | --- |
| **Close-Up Hands** | `3.2` px | `2.3` px | `3.9` px | `1.7×` | `86–92%` of frame |
| **Dynamic Action / Combat** | `2.2` px | `1.5` px | `2.6–3.2` px | `1.7–2.1×` | `70–80%` W × `89–96%` H |
| **Detailed Clothed Character / Firearms** | `1.5` px | `1.1–1.5` px | `2.1–2.2` px | `1.4–2.0×` | Full-body centered (~`50%` X/Y) |
| **Multi-Angle Turnaround / Mannequin** | `1.5–1.6` px | `1.1–1.6` px | `2.2–2.3` px | `1.4–2.0×` | `66–88%` H |

### Stroke-Weight Hierarchy Rules for `sumi` `pen_path`

Scale your base pen size `S = H * (1.6 to 2.2) / 1000` (e.g., `2.5–3.5 px` on a `1600 px` tall canvas), then modulate per-node `pressure`:

1. **Foreground overlap & extreme foreshortening (`pressure: 1.15–1.45`)**: Any limb, hand, foot, or weapon thrusting toward the camera gets the heaviest contour where it cuts across behind forms.
2. **Outer silhouette & shadow-side contours (`pressure: 0.90–1.15`)**: Continuous, confident outer boundary; slightly heavier on the shadow side and under-planes (jaw underside, chin, armpit, hip overhang, shoe sole).
3. **Occlusion T-junctions (`pressure: 1.10–1.35`)**: Briefly thicken the exact V/T-notch where two forms meet (neck-to-collar, bang V-partings, elbow crease, overlapped limbs) — this creates the "SAI卡点" (line-art crispness anchor).
4. **Interior anatomy & fabric folds (`pressure: 0.35–0.60`)**: Clavicles, sternum, ribcage arch, kneecap diamond, shin crest, minor cloth tension wrinkles — always clearly lighter than the silhouette and often left **open-ended** rather than closed loops.
5. **Tapered stroke ends (`pressure: 0.15–0.25`)**: Start and end interior folds, hair tips, and muscle ticks with low pressure so strokes breathe into the form instead of terminating in blunt dots.

---

## 2. Structural Construction Landmarks (Head-Unit Ratios)

Always construct a fast blue-pencil (`#4a6fa5`, `opacity: 0.4`) mannequin before clothing or final ink — or generate one directly with `scripts/pose_blueprint.py`.

### Standard Anime/Manga Proportions (Standing, Eye-Level)

| Style Archetype | Total Height (Head Units) | Crotch / Hip Midpoint | Shoulder Width | Waist Width |
| --- | --- | --- | --- | --- |
| **Cute / Moe Youth** | `5.5–6.0 H` | `~3.0 H` from crown | `1.4–1.6 H` | `0.9–1.0 H` |
| **Modern Urban Anime (Female)** | `6.5–7.0 H` | `~3.4–3.6 H` | `1.5–1.7 H` | `0.95–1.1 H` |
| **Modern Urban Anime (Male) / Action** | `7.0–7.8 H` | `~3.6–3.9 H` | `1.9–2.2 H` | `1.3–1.5 H` |

### Key Landmarks to Draw on the `Sketch` Layer

- **Head sphere + crosshairs**: Draw an oval cranium, jaw wedge, **vertical facial centerline** (curves with yaw!), and **horizontal brow/eye curve** (arcs upward in low-angle views, downward in high-angle views). Ears sit between the brow line and nose base.
- **Ribcage egg + Pelvis box/briefs**: Connect them with a continuous **C-curve or S-curve spine** (never stack two rigid vertical rectangles!). Mark sternum line, clavicle V-bar, and iliac crest/underwear-line wrap to lock 3D torso twist immediately.
- **Joint rhythm**: Elbow aligns near the bottom of the ribcage/waist (`~2.8–3.0 H`); wrist reaches mid-thigh (`~3.7–4.0 H`); knee sits halfway between hip socket and sole. Mark kneecaps with a small diamond/oval and curve the calf slightly outward on the lateral side and lower on the medial side.
- **Contrapposto & weight balance**: When weight rests on one leg, the **pelvis tilts up** on the weight-bearing hip and the **shoulders counter-tilt down** on that same side. Drop a vertical plumb line from the pit of the neck (suprasternal notch) straight to the weight-bearing foot to verify balance.

---

## 3. Locomotion, Combat & Weapon Pose Ergonomics

### Walking, Running, Jumping & Crouching

- **Walk stride**: Center of gravity (COG) falls *between* the two feet. Opposite arm and leg swing forward together (shoulder axis rotates counter to hip axis). Rear heel lifts first; front heel strikes with toe angled slightly up.
- **Sprint / Run**: Torso leans forward `15–30°` ahead of the feet (controlled falling!). Both feet leave the ground in the flight phase; elbows bend sharply `~70–95°` driving front-to-back rather than flailing sideways.
- **Dynamic Jump / Leap**: Commit the entire body from fingertips through spine to trailing toes onto **one sweeping C-curve or S-curve line of action**. Stagger the legs (one knee tucked high, one leg extended back) for instant silhouette readability — avoid symmetrical "star-jump" stiffness unless intentional.
- **Crouch / Stairs / Kneel**: Compress the abdomen over the forward thigh; push the pelvis back to counterbalance forward shoulders; keep planted soles aligned with the ground perspective plane (stairs/floor lines).

### Unarmed Combat, Melee Weapons & Firearms

- **Punches & Kicks**: Power comes from **hip-to-shoulder torque**, not an isolated arm. In a straight punch, the punching shoulder drives forward past the chin while the guard hand tucks tight beside the cheek; in a high kick, the torso leans away to counterbalance the raised leg while the standing foot pivots open (`45–90°`).
- **Extreme Foreshortening (Camera-Thrust Limbs)**:
  - A fist, open palm, foot sole, or blade tip reaching straight toward the lens scales up to **`1.5×–2.5×` head width**!
  - Let the forearm/shin **compress and disappear behind** the foreground hand/foot — show **overlap arcs** (curved cuffs/forearm cylinders wrapping behind the wrist/ankle) rather than drawing a full-length limb.
  - Thicken foreground lines (`1.2–1.5×` base pen size) and keep receding torso lines lighter (`0.7–0.85×`).
- **Melee Weapons (Swords, Bats, Staves, Bows)**:
  - **Two-handed swing (bat/katana)**: Hands touch or sit tightly spaced on the grip; wrists stack along a diagonal cutting plane; follow the blade/bat arc through the shoulders and lead knee.
  - **Bow draw**: Bow arm locks straight toward target; drawing elbow pulls *high and back* in line with the arrow shaft, anchoring the drawing fingers near the jaw/ear.
- **Firearms (Pistols, Rifles, Snipers)**:
  - **Two-handed pistol / Weaver / Isosceles stance**: Align dominant eye → iron sights → wrist → forearm along one clean ray; support hand wraps snugly around the firing hand's fingers (never dangling underneath).
  - **Rifle / Shotgun / Prone Sniper**: Stock butts firmly into the shoulder pocket, head tilts slightly to achieve cheek weld along the stock, support elbow tucks underneath the forend rather than flaring out flat.

---

## 4. 38-Angle Camera Perspective System

Distilled from the 1,378-image 38-view turntable reference series. Use this exact elevation/azimuth model when planning camera angle before sketching:

| View Band | Camera Elevation | Azimuth Progression | Key Foreshortening & Drawing Rules |
| --- | --- | --- | --- |
| **Eye-Level (`#1–#12`)** | `0°` (horizon at chest/waist) | `0°` front → `330°` in `30°` steps (`#4` = 90° right profile, `#7` = 180° back, `#10` = 270° left profile) | True vertical head-unit proportions; head crosshairs nearly straight; horizontal eye/shoulder/hip lines remain nearly parallel. |
| **High-Angle / 俯视 (`#13–#24`)** | `+30° to +35°` (looking down) | `0°` → `330°` in `30°` steps | Head & upper shoulders enlarge (`~1.15–1.25×` relative visual weight); neck partially hides behind chin/trapezius; torso & legs foreshorten downward toward small, closer-together feet; brow/collar/belt wrap curves **arc downward (smile curve)**. |
| **Low-Angle / 仰视 (`#25–#36`)** | `-25° to -35°` (looking up) | `0°` → `330°` in `30°` steps | **Draw a perspective ground-plane trapezoid under the soles first!** Feet & calves dominate foreground (`1.2–1.4×`); jaw underside & ribcage under-planes become visible; shoulders overlap lower head; brow/belt curves **arc upward (frown curve)**. |
| **Bird's-Eye (`#37`)** | `+85° to +90°` (zenith) | Top-down | Crown of head and shoulder tops fill center; nose/chin barely peek out; feet project directly beneath the stride envelope on the floor plane. |
| **Worm's-Eye (`#38`)** | `-85° to -90°` (nadir) | Bottom-up | Soles of feet form huge foreground anchors; shins/thighs converge rapidly inward toward pelvis, torso underside, and small chin/head crown. |

### Two-Figure Interaction & Occlusion Rules

When drawing two interacting characters (sparring, embracing, walking side-by-side, back-to-back):
1. **Commit depth ordering per limb before inking**: Decide explicitly which arm/shoulder/leg is in front and break the rear figure's contour cleanly at every crossing — never allow ambiguous "kissing tangents" where two outlines merge into one line.
2. **Stagger head heights & tilts**: Even a `0.15–0.3 H` height difference or slight opposing head tilt keeps dual silhouettes instantly legible from every angle.
3. **Anchor shared contact points first**: Sketch clasped hands, shoulder grabs, or colliding strikes *before* routing the connecting arms so limbs never stretch unnaturally.

---

## 5. Clothed Figure & Fold Grammar

Distilled from clean modern urban manga line-art (`cs283`):

- **Wrap fabric around the body cylinder**: Collars, cuffs, waistbands, skirt hems, and boot tops follow the **3D cross-contour curve** of the underlying limb/torso (curving up in low-angle, down in high-angle). Add a subtle second edge (`2–5 px`) for fabric thickness at collars, lapels, and sleeve cuffs.
- **Anchor folds to tension/compression points only** (do not draw random wavy stripes):
  - **Pinch/compression folds**: Radiate tightly at the *inside* of bent elbows, bent knees, seated lap creases, and waist tucks.
  - **Tension pull lines**: Long, straighter sparse strokes stretching from an anchor button, shoulder seam, or raised arm across the chest/back.
  - **Gravity drape / pipe folds**: Vertical tapered folds hanging softly below loose hems, coats, and sleeves.
- **Keep the outer garment silhouette clean**: Break interior fold strokes *before* they slam awkwardly into the outer silhouette unless an actual fold edge pokes out into the profile.

---

## 6. Translating to `sumi` Tools

1. **Generate or draw the construction guide**:
   - Run `python scripts/pose_blueprint.py --pose <name> --width W --height H --camera eye|high|low --layer <sketch_id>` to get an exact `apply_commands` payload for a clean blue-pencil mannequin, **or** query a local reference with `scripts/lineart_ref.py search` and load it via `set_reference(path=...)` + `compare_view`.
2. **Ink in regional passes on a pen layer**:
   - Create `add_pen_layer(name="Lineart")` above `Sketch`.
   - Ink outer silhouette first (`size ≈ 1.8–2.2 px / 1000 px H`), then interior anatomy/folds (`0.4–0.6×` pressure), then thicken occlusion junctions (`edit_pen_paths(action="pressure")`) and trim crossings (`edit_pen_paths(action="erase", extent="intersection")`).
3. **Audit with `get_canvas(region=..., grid=100)`**: Verify head-to-body ratio, ground-plane alignment of both feet, and clean silhouette readability with `Sketch` temporarily hidden (`set_layer(visible=false)`).
