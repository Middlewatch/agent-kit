# FreeCAD 1.1 and FDM 3D-Printing Reference

Read the relevant section when framing a part's design options, diagnosing a
fragile feature tree, or proposing the next starter project.

## FreeCAD 1.1 parametric habits

- **Default workbench: `PartDesign`.** Start each printable solid as one
  `PartDesign::Body`. Keep one contiguous solid per body even though FreeCAD
  1.1 defaults `AllowCompound` to `True`: floating fragments inside one body
  export together and complicate slicing. Split distinct physical parts into
  separate bodies.
- **Parameters: `App::VarSet` first.** FreeCAD 1.0+ ships `App::VarSet`
  natively. Prefer a `VarSet` over `Spreadsheet` for 3D-print parameters
  (wall thickness, hole clearance, overall envelope) because properties carry
  units directly (`App::PropertyLength`), autocomplete in expressions
  (`Params.Clearance`), and avoid cell-alias boilerplate. Use `Spreadsheet` only
  when tabular lookups or calculated BOMs justify it.
- **Sketcher discipline:**
  - Constrain geometry with geometric constraints (`Coincident`, `Horizontal`,
    `Vertical`, `Equal`, `Symmetric`, `Tangent`, `Perpendicular`) before adding
    numeric dimensions. Repeating the same dimension twice is a smell when
    `Equal` or `Symmetric` captures the real intent.
  - Anchor every sketch to the Origin (`(0,0)`) or a well-defined construction
    centerline so the solver reaches `Fully constrained` (0 DoF).
  - Keep individual sketches simple. Two simple sketches plus a `Pocket` or
    `Pattern` beat one tangled master sketch with 60 constraints.
  - Turn helper lines into **Construction geometry** (blue) so `Pad`/`Pocket`
    only sees the real closed profile.
- **Attachment hierarchy (topological stability):** FreeCAD 1.0/1.1 mitigates
  the Topological Naming Problem, yet referencing generated faces still breaks
  more easily than referencing stable datums when an upstream sketch adds or
  removes edges. Prefer attaching sketches in this order:
  1. Origin planes (`XY_Plane`, `XZ_Plane`, `YZ_Plane`), with an
     `AttachmentOffset` driven by a `VarSet` expression when the sketch sits at
     a known height or distance.
  2. A `DatumPlane` anchored to an origin plane or master sketch.
  3. A generated face, only for local secondary features unlikely to change
     upstream topology, and note the trade-off when choosing it.
- **Dress-up ordering:** Place `Fillet` and `Chamfer` features last in the
  `Body` tree. Applying them early creates extra edges that break downstream
  sketches and pockets; applying them last lets the owner suppress or adjust
  them without cascading errors.
- **Export format for modern slicers (QIDI Studio / Orca-derived):**
  - **STEP (`.step`)** is the default export for single-body functional parts:
    preserves analytic curves (cylinders, fillets) without pre-tessellation and
    lets the slicer control arc resolution.
  - **3MF (`.3mf`)** is the default when carrying multiple bodies or unit
    metadata cleanly in one package.
  - **STL (`.stl`)** is fallback only. When exporting STL, check mesh deviation
    settings in `Mesh` workbench (`Tessellate shape`) rather than relying on
    coarse viewport defaults, and remember STL carries no unit metadata.

## FDM Design for Manufacturing (enclosed CoreXY, 0.4 mm nozzle baseline)

Check the owner's installed slicer profile (`~/.config/QIDIStudio/system/`) for
actual nozzle size and build volume before applying defaults. Starting rules for
a 0.4 mm nozzle (refine in `TUTORIAL.md` once the owner prints test coupons):

- **Wall thickness:** Size thin walls as multiples of extrusion line width
  (about 0.42 to 0.45 mm per perimeter on a 0.4 mm nozzle). Aim for at least
  1.6 mm (3 to 4 walls) on brackets or enclosures and 2.4 mm+ where fasteners
  or clips carry load.
- **Mating clearances (starting estimates, material-dependent):**
  - Tight / press fit: 0.10 to 0.15 mm per side.
  - Sliding / slip fit: 0.20 to 0.30 mm per side.
  - Loose / hinge / print-in-place clearance: 0.35 to 0.50 mm per side.
  Put clearance in a `VarSet` property so a tight test print takes one number
  edit and one re-export.
- **Orientation and layer adhesion:** Parts are weakest in tension across Z
  layers. Orient brackets, clips, and hooks so primary bending loads run along
  continuous XY perimeters rather than pulling layers apart.
- **Overhangs and bed-contact edges:**
  - Keep unsupported overhangs at or below 45 degrees from vertical.
  - On the bottom face touching the build plate, use a **45-degree chamfer**
    instead of a fillet. A bottom fillet starts nearly horizontal and curls.
  - On vertical walls with horizontal through-holes, either accept a slight top
    flatness or add a 45-degree teardrop peak so the top prints without support.
- **Holes and fasteners:**
  - Vertical holes tend to print slightly undersized (0.1 to 0.2 mm) due to
    extruded filament pulling inward around curves. Drive fastener clearances
    from `VarSet` or plan a drill/ream pass.
  - Counterbores facing the build plate create floating annular bridges. Add a
    one-layer sacrificial bridge (0.2 mm) across the small through-hole or step
    the bridge with a rectangular pocket so it prints support-free.
  - For heat-set brass inserts, model the boss wall thick enough to survive
    melting (typically 1.6 to 2.0 mm radial wall around the insert OD) and add
    a small lead-in chamfer at the mouth.
- **Enclosed heated-chamber materials (ABS, ASA, PA-CF):** Account for material
  shrinkage (higher than PLA/PETG) on long spans and tight mating fits, avoid
  sharp internal 90-degree corners where warp stress concentrates (add inner
  fillets), and keep large flat footprints chamfered or relieved against corner
  lift.

## Starter progression ladder

Use this ladder only when the owner asks what to design next rather than
bringing his own part. Each part produces a useful shop print and adds 1 or 2
new CAD mechanics:

1. **Tolerance and clearance coupon** (15 to 25 min print): `PartDesign::Body`,
   `App::VarSet`, one fully constrained `Sketch` on `XY_Plane`, `Pad`, `Pocket`,
   STEP export, QIDI Studio slice, and caliper measurement. Output: real
   clearance numbers for his printer and primary filament, logged in
   `TUTORIAL.md`.
2. **Parametric cable clip or desk hook**: Print-orientation trade-offs
   (layer-line strength), construction geometry, `Symmetric` and `Equal`
   constraints, bottom-edge `Chamfer` versus side `Fillet` dress-up ordering.
3. **Custom grid bin or tool holder**: Offset sketch from `XY_Plane` using a
   `VarSet` expression (avoiding generated-face attachment), `Thickness` or
   pocketed cavities, `LinearPattern` or `PolarPattern`, and wall-thickness
   multiples.
4. **Two-part mating enclosure or lid box**: Multiple `PartDesign::Body` objects
   in one document, shared `VarSet` driving both bodies plus a clearance
   parameter, `SubShapeBinder` (or master sketch) for aligned screw bosses,
   sacrificial counterbore bridge, and a test-fit iteration loop.
5. **Threaded or hinged functional print**: `Hole` feature or `Helix` /
   heat-set insert bosses, `DatumPlane` at an angle, `Revolve` or `Loft`, and
   multi-body clearance inspection before slicing.
