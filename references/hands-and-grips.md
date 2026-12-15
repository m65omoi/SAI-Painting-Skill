# Hand Anatomy, Grip Archetypes & `sumi` Inking Guide

Distilled from 790 high-resolution hand and object-holding line-art studies (`手部线稿全集`: daily holds, work/study tools, leisure gestures, combat/weapon grips, and paired hands).

Hands are the most common failure point in AI painting because models draw isolated "sausage tubes" stuck onto a flat circle. Build every hand from **volumes, arches, and finger groups** instead.

---

## 1. Fundamental Hand Proportions & Geometry

1. **Length ratio**: Palm length (wrist crease to middle-finger MCP knuckle) **≈ middle finger length** (`1 : 1`, or `1 : 0.92` on softer/younger hands).
2. **Palm shape**: A **slightly flared trapezoid / wedge** (narrower at the wrist, wider across the four MCP knuckles), thickest along the thumb base (thenar eminence) and outer edge (hypothenar pad). Never draw a symmetric square or circle.
3. **Wrist anatomy**: Taper into the wrist crease and indicate the **ulnar styloid bump** on the pinky side of the forearm + subtle flexor/extensor tendon ticks (`pressure: 0.35–0.45`) when the wrist bends or bears weight.
4. **The Curved Knuckle Arch**:
   - The 4 MCP knuckles do **not** lie on a straight horizontal line — they form a clear **convex arch peaking at the middle finger** (index slightly lower, ring lower, pinky stepped sharply down and back!).
   - Extended fingertips follow an even stronger parabolic arch: **middle longest → index & ring ~0.88–0.92× → pinky ~0.72–0.78×** (pinky tip reaches roughly the ring finger's top DIP joint).
5. **Thumb saddle independence**:
   - The thumb attaches **low on the radial side of the palm** (almost at the wrist), angled `~35–55°` out of the palm plane so it opposes the other fingers in 3D.
   - Its base forms a tear-drop **thenar pad** on the palm side and a triangular **webbing bridge** joining the index finger's base.
6. **Phalanx rhythm & joint planes**:
   - Each finger has 3 rigid bony segments (`proximal > middle > distal`; roughly `proximal ≈ middle + distal`).
   - Fingers bend **only at the 3 joints** (MCP, PIP, DIP) — draw slight straight/angular planes along each phalanx with crisp crease ticks at the joints, never rubbery noodles!
7. **Finger Grouping Rule (Anti-"Starfish" Law)**:
   - Natural hands almost always group fingers into **`1 + 2 + 1`** (index separate, middle + ring paired together, pinky relaxed/separate) or **`2 + 2`** or **`3 + 1`**.
   - Never space all four fingers at identical angles with identical bends unless drawing an intentionally rigid splayed gesture.

---

## 2. The 5 Distilled Grip Archetypes

### A. Study / Work / Precision Tool Grips (`cw700`)
- **Tripod pen / stylus grip**: Index finger arches gently over the barrel; thumb pad presses against the side opposing the index; middle finger cradles underneath the shaft; ring and pinky curl naturally inward into the palm as a stacked group.
- **Flat-surface / keyboard / drawing-desk rest**: Wrist hovers slightly elevated while fingertips curve down onto a shared contact plane; proximal knuckles rise into a gentle bridge; fingertips flatten slightly against the tabletop.
- **Edge pinch / paper / ruler hold**: Thumb pad flattens firmly against one face while curled index/middle pads clamp the opposite edge; draw a clear gap or fold in the held material where pressure compresses it.

### B. Daily Object Holds (`cw703`)
- **Cylindrical wrap (cups, bottles, railings)**: Draw the **object cylinder first** on the `Sketch` layer! Wrap the four fingers around the far/side contour along parallel tilted ellipses, with the thumb opposing higher or wrapping across the front.
- **Phone / flat-slab cradle**: Pinky often acts as a bottom shelf beneath the device while middle/ring/index curl around the far edge and the thumb sweeps freely across the front screen plane.
- **Delicate face / glasses adjustment**: One or two active fingers (usually index + middle) extend sharply toward the bridge/frame while unused fingers curl softly back with staggered depths.
- **Relaxed open hand**: Fingers curve progressively more tightly from index (most open) to pinky (most curled) — a natural cascading spiral.

### C. Leisure & Dynamic Manipulation (`cw701`)
- **Two-hand opposing torque (opening a jar/lid)**: Lower hand locks in a tight cup around the base (showing curled finger pads + palm crease); upper hand drapes over the cap with pronounced MCP knuckle ridges and tension lines radiating back into the wrist tendons.
- **Tossing / catching / cupped palm**: Hollow the center of the palm by curving both the thenar and hypothenar edges inward; fingers curl into staggered overlapping arcs seen partly end-on (foreshortened cylindrical tips).

### D. Combat, Fist & Weapon Grips (`cw702`)
- **Tight Boxing / Combat Fist**:
  - Four fingers fold tightly onto the palm so their **proximal phalanges form a flat, blocky front plane** with crisp diagonal knuckle stairs stepping down from index to pinky.
  - **Thumb ALWAYS wraps across the outside** of the index and middle fingers' middle phalanges — never tuck the thumb inside the fist or leave it floating loosely out to the side!
  - Align the wrist straight with the forearm knuckles (no fragile downward wrist bend on impact).
- **Sword / Bat / Staff Hilt Grip**:
  - The handle runs **diagonally across the palm** (from index base toward the outer heel of the palm) so the wrist stays strong and aligned with the swing.
  - Pinky and ring fingers clamp tightest at the pommel end; index wraps slightly looser higher up; knuckles step sequentially along the handle axis.
- **Firearm / Trigger Grip**:
  - Middle, ring, and pinky wrap firmly around the grip frame; thumb rides high along the slide/frame shelf; **index finger isolates cleanly forward** onto the trigger guard or trigger face.

### E. Paired / Two-Hand Interactions (`cw704`)
- **Hand-holding / Palm & Wrist Clasp**: Establish **strict depth priority** before inking — whichever hand wraps on top keeps an unbroken outer silhouette that cleanly terminates the underneath hand's strokes.
- **Interlaced fingers**: Alternate finger cylinders strictly (`A1, B1, A2, B2...`) along a single shared knuckle arc, darkening the tiny recessed crevices (`pressure: 1.15–1.3`) between pressed fingers.
- **Gentle touch (cheek / hair / wiping tear)**: Let fingertips conform gently to the curved surface behind them with light interior lines (`pressure: 0.35–0.5`) and zero hard dark outline pressing into soft skin.

---

## 3. Direct `sumi` Hand Inking Recipe

Calibrated from measured stroke widths across 790 clean hand studies (median **`3.2 px / 1000 px`** on close-ups; scale down proportionally when the hand is part of a full-body figure!):

1. **Construction (`Sketch` layer, blue `#4a6fa5`, `opacity: 0.4`)**:
   - Step 1: Wrist centerline + trapezoidal palm box + thumb-saddle triangle.
   - Step 2: Held object volume (cylinder / box / rod) *before* routing fingers!
   - Step 3: Knuckle arch curve + 3-segment stick chains for each finger respecting `1+2+1` or `2+2` grouping.
   - Optional shortcut: generate an immediate scaffold via `python scripts/pose_blueprint.py --pose hand_open|hand_fist|hand_pen_grip|hand_cup_grip --width W --height H --layer <sketch_id>`.
2. **Vector Inking (`add_pen_layer`)**:
   - **Outer hand contour (`pressure: 0.95–1.15`)**: Clean continuous sweeps along forearm → wrist → palm edge → outer fingers.
   - **Finger overlap crevices (`pressure: 1.15–1.30`)**: Slightly accentuate the tiny T/V notches where foreground fingers overlap behind fingers or the palm.
   - **Palm creases & joint ticks (`pressure: 0.35–0.50`, short open strokes)**: Use 1–2 crisp curved strokes for the thenar crease and heart/head palm line, plus tiny broken ticks at PIP/DIP knuckles — **never close palm creases into heavy dark loops**.
   - **Fingernails (`pressure: 0.25–0.40`)**: On medium/close views, suggest only the U-shaped cuticle/side boundary on clearly dorsal fingertips; on distant full-body shots, **omit fingernails completely** so tips stay clean!
3. **Zoomed Verification**:
   - Always inspect hands with `get_canvas(region=[x0, y0, x1, y1], max_size=512)` (at least 2×–4× effective zoom) before coloring. Verify: exact finger count (5!), thumb opposition side (correct left vs right hand!), knuckle arch curve, and clean overlap breaks against any held object.

---

## 4. Top 6 AI Hand Drawing Errors (Checklist)

| Mistake | Visual Symptom | Immediate Fix in `sumi` |
| --- | --- | --- |
| **Wrong hand chirality** | Thumb placed on the pinky side for palm-up vs back-of-hand view | Check palm-facing rule: looking at **right palm**, thumb is on the **right**; looking at **back of right hand**, thumb is on the **left**. |
| **Starfish fingers** | All 4 fingers equally spaced & equally straight | Regroup middle + ring closer together (`1+2+1`) and cascade curl progressively toward pinky. |
| **Flat knuckle shelf** | All 4 finger bases aligned on a flat horizontal line | Raise middle MCP highest and step pinky MCP sharply lower and back. |
| **Rubber-hose fingers** | Smooth curved tubes with no joint corners | Add subtle angular bends strictly at PIP and DIP joints with small crease ticks. |
| **Floating / clipping props** | Held cup/sword doesn't align through the palm | Draw the object's full axis first on `Sketch`, then wrap fingers around it with clean occlusion breaks. |
| **Over-rendered creases/nails** | Heavy black boxes around nails and deep black palm scars | Lower interior `pen_path` node `pressure` to `0.3–0.45` and keep crease lines short and open. |
