#!/usr/bin/env python3
"""Read-only diagnostic inspector for FreeCAD (.FCStd) and exported print files.

Inspects feature trees, sketch solver status, attachment stability, VarSet or
Spreadsheet parameters, solid validity, mesh manifoldness, and bounding-box fit
against a printer build volume. Never saves or modifies the input file.

Usage:
    python3 inspect_model.py <path> [--bed X,Y,Z]
"""

from __future__ import annotations

import argparse
from collections import Counter
import os
from pathlib import Path
import sys


def _import_freecad():
    candidates = []
    if env_dir := os.environ.get("FREECAD_LIB_DIR"):
        candidates.append(env_dir)
    candidates.extend(
        [
            "/usr/lib/freecad/lib",
            "/usr/lib64/freecad/lib",
            "/usr/local/lib/freecad/lib",
            "/usr/lib/freecad-python3/lib",
        ]
    )
    for path in candidates:
        if os.path.isdir(path) and path not in sys.path:
            sys.path.append(path)
    try:
        import FreeCAD  # type: ignore
        import Mesh  # type: ignore
        import Part  # type: ignore
    except ImportError as exc:
        sys.stderr.write(
            f"error: could not import FreeCAD Python modules ({exc}). "
            "Set FREECAD_LIB_DIR to the directory containing FreeCAD.so.\n"
        )
        sys.exit(2)
    return FreeCAD, Part, Mesh


DIMENSIONAL_TYPES = frozenset(
    {
        "Distance",
        "DistanceX",
        "DistanceY",
        "Radius",
        "Diameter",
        "Angle",
        "Weight",
    }
)


def parse_bed(spec: str | None) -> tuple[float, float, float] | None:
    if not spec:
        return None
    parts = [p.strip() for p in spec.replace("x", ",").split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("bed must be X,Y,Z in mm (for example 320,320,300)")
    return tuple(float(p) for p in parts)  # type: ignore[return-value]


def format_bbox(bb, bed: tuple[float, float, float] | None) -> str:
    x, y, z = bb.XLength, bb.YLength, bb.ZLength
    line = f"{x:.2f} x {y:.2f} x {z:.2f} mm (Z range {bb.ZMin:.2f}..{bb.ZMax:.2f})"
    if bed:
        bx, by, bz = bed
        fits_xy = (x <= bx and y <= by) or (y <= bx and x <= by)
        fits_z = z <= bz
        status = "FITS" if (fits_xy and fits_z) else "EXCEEDS"
        line += f" [{status} bed {bx:.0f}x{by:.0f}x{bz:.0f} mm]"
    return line


def format_support(obj) -> str:
    if not hasattr(obj, "AttachmentSupport"):
        return "none"
    support = getattr(obj, "AttachmentSupport", None)
    if not support:
        return "unattached"
    items = []
    face_attached = False
    for ref_obj, sub_names in support:
        ref_name = getattr(ref_obj, "Name", str(ref_obj))
        ref_type = getattr(ref_obj, "TypeId", "")
        subs = [s for s in sub_names if s] if isinstance(sub_names, (list, tuple)) else ([sub_names] if sub_names else [])
        if subs:
            items.append(f"{ref_name}:{','.join(subs)}")
            if any(s.startswith(("Face", "Edge", "Vertex")) for s in subs) and "Plane" not in ref_type:
                face_attached = True
        else:
            items.append(ref_name)
    text = ", ".join(items)
    if face_attached:
        text += " [attached to generated geometry]"
    return text


def inspect_sketch(sk, indent: str = "    ") -> None:
    try:
        sk.solve()
    except Exception:
        pass
    map_mode = getattr(sk, "MapMode", "Deactivated")
    support = format_support(sk)
    print(f"{indent}Attachment: MapMode={map_mode}, Support={support}")
    if hasattr(sk, "AttachmentOffset"):
        off = sk.AttachmentOffset
        if off.Base.Length > 1e-6 or abs(off.Rotation.Angle) > 1e-6:
            print(
                f"{indent}Offset: pos=({off.Base.x:.2f}, {off.Base.y:.2f}, {off.Base.z:.2f}) mm, "
                f"rot={off.Rotation.Angle * 57.2957795:.2f} deg"
            )

    geo_count = getattr(sk, "GeometryCount", 0)
    const_geo = sum(1 for i in range(geo_count) if sk.getConstruction(i))
    constraints = getattr(sk, "Constraints", [])
    dim_count = sum(1 for c in constraints if c.Type in DIMENSIONAL_TYPES)
    geo_const_count = len(constraints) - dim_count
    type_counts = Counter(c.Type for c in constraints)

    dof = getattr(sk, "DoF", "?")
    fully = getattr(sk, "FullyConstrained", False)
    state = "Fully constrained" if fully else f"Under-constrained ({dof} DoF)"
    print(
        f"{indent}Solver: {state}; geometry={geo_count} ({const_geo} construction), "
        f"constraints={len(constraints)} ({geo_const_count} geometric, {dim_count} dimensional)"
    )
    if type_counts:
        summary = ", ".join(f"{k}:{v}" for k, v in type_counts.most_common())
        print(f"{indent}Constraint breakdown: {summary}")

    open_verts = getattr(sk, "OpenVertices", [])
    if open_verts:
        sample = ", ".join(f"({v[0]:.2f}, {v[1]:.2f})" for v in open_verts[:6])
        more = f" (+{len(open_verts) - 6} more)" if len(open_verts) > 6 else ""
        print(f"{indent}ALERT OpenVertices ({len(open_verts)}): {sample}{more}")

    for attr, label in (
        ("ConflictingConstraints", "Conflicting"),
        ("RedundantConstraints", "Redundant"),
        ("PartiallyRedundantConstraints", "Partially redundant"),
        ("MalformedConstraints", "Malformed"),
    ):
        vals = getattr(sk, attr, [])
        if vals:
            print(f"{indent}ALERT {label} constraints: {list(vals)}")

    ext = getattr(sk, "ExternalGeometry", [])
    if ext:
        print(f"{indent}ExternalGeometry refs: {len(ext)}")

    exprs = getattr(sk, "ExpressionEngine", [])
    if exprs:
        shown = ", ".join(f"{prop}={expr}" for prop, expr in exprs[:8])
        print(f"{indent}Expressions: {shown}")


def inspect_varset(obj) -> None:
    print(f"  VarSet {obj.Name} ({obj.Label}):")
    base_props = set(obj.PropertiesList)
    shown = 0
    for prop in sorted(base_props):
        group = obj.getGroupOfProperty(prop)
        if group in ("", "Base") and prop in ("ExpressionEngine", "Label", "Label2", "Visibility"):
            continue
        val = getattr(obj, prop, None)
        print(f"    {group}.{prop} = {val}")
        shown += 1
    if shown == 0:
        print("    (no user properties yet)")


def inspect_spreadsheet(obj) -> None:
    print(f"  Spreadsheet {obj.Name} ({obj.Label}):")
    aliases = []
    for prop in sorted(obj.PropertiesList):
        if prop in ("cells", "columnWidths", "rowHeights", "ExpressionEngine", "Label", "Label2", "Visibility"):
            continue
        try:
            val = obj.get(prop)
            aliases.append((prop, val))
        except Exception:
            continue
    if aliases:
        for name, val in aliases:
            print(f"    {name} = {val}")
    else:
        print("    (no aliased cells found)")


def inspect_feature_line(obj, tip_name: str | None) -> str:
    status = obj.getStatusString()
    states = [s for s in getattr(obj, "State", []) if s != "Up-to-date"]
    flags = []
    if tip_name and obj.Name == tip_name:
        flags.append("TIP")
    if status != "Valid":
        flags.append(f"STATUS={status}")
    if states:
        flags.append(f"STATE={','.join(states)}")
    label_part = f" [{obj.Label}]" if obj.Label != obj.Name else ""
    flag_part = f" ({'; '.join(flags)})" if flags else ""
    return f"{obj.Name}{label_part} <{obj.TypeId}>{flag_part}"


def inspect_fcstd(path: Path, bed: tuple[float, float, float] | None, FreeCAD) -> int:
    import zipfile

    has_thumb = False
    try:
        with zipfile.ZipFile(path, "r") as zf:
            has_thumb = "thumbnails/Thumbnail.png" in zf.namelist()
    except zipfile.BadZipFile:
        sys.stderr.write(f"error: {path} is not a valid .FCStd archive\n")
        return 1

    doc = FreeCAD.openDocument(str(path), hidden=True)
    try:
        ver = ".".join(FreeCAD.Version()[:3])
        print(f"File: {path}")
        print(f"FreeCAD: {ver} | Document: {doc.Name} | Objects: {len(doc.Objects)} | Thumbnail: {'yes' if has_thumb else 'no'}")

        errors = []
        for obj in doc.Objects:
            status = obj.getStatusString()
            if status != "Valid" or "Invalid" in getattr(obj, "State", []):
                errors.append((obj.Name, obj.TypeId, status, list(obj.State)))
        if errors:
            print("Errors:")
            for name, tid, status, st in errors:
                print(f"  ALERT {name} <{tid}>: {status} (state={st})")
        else:
            print("Errors: none")

        varsets = [o for o in doc.Objects if o.TypeId == "App::VarSet"]
        sheets = [o for o in doc.Objects if o.TypeId == "Spreadsheet::Sheet"]
        if varsets or sheets:
            print("Parameters:")
            for vs in varsets:
                inspect_varset(vs)
            for sh in sheets:
                inspect_spreadsheet(sh)

        origin_items = set()
        for obj in doc.Objects:
            if obj.TypeId == "App::Origin":
                origin_items.add(obj.Name)
                for feat in getattr(obj, "OriginFeatures", []):
                    origin_items.add(feat.Name)

        seen_in_body = set()
        bodies = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]
        for body in bodies:
            tip_name = body.Tip.Name if body.Tip else None
            print(f"\nBody: {body.Name} [{body.Label}] | Tip: {tip_name or 'none'} | AllowCompound: {getattr(body, 'AllowCompound', False)}")
            shape = getattr(body, "Shape", None)
            if shape and not shape.isNull():
                solids = len(shape.Solids)
                valid = shape.isValid()
                closed = shape.isClosed() if solids == 1 else False
                vol_cm3 = shape.Volume / 1000.0
                print(f"  Shape: solids={solids}, valid={valid}, closed={closed}, volume={vol_cm3:.2f} cm^3")
                print(f"  BBox:  {format_bbox(shape.BoundBox, bed)}")
                if solids > 1:
                    print("  ALERT Body shape contains multiple solids")
                if not valid:
                    print("  ALERT Body shape failed Shape.isValid()")
            else:
                print("  Shape: empty")

            print("  Tree:")
            for child in body.Group:
                seen_in_body.add(child.Name)
                if child.Name in origin_items:
                    continue
                print(f"    - {inspect_feature_line(child, tip_name)}")
                if child.TypeId == "Sketcher::SketchObject":
                    inspect_sketch(child, indent="        ")
                else:
                    exprs = getattr(child, "ExpressionEngine", [])
                    if exprs:
                        shown = ", ".join(f"{p}={e}" for p, e in exprs[:6])
                        print(f"        Expressions: {shown}")

        # Report non-body modeling objects (Part workbench solids, loose sketches, etc.)
        loose = [
            o
            for o in doc.Objects
            if o.Name not in seen_in_body
            and o.Name not in origin_items
            and o.TypeId not in ("PartDesign::Body", "App::VarSet", "Spreadsheet::Sheet")
        ]
        if loose:
            print("\nTop-level objects outside PartDesign::Body:")
            for obj in loose:
                print(f"  - {inspect_feature_line(obj, None)}")
                if obj.TypeId == "Sketcher::SketchObject":
                    inspect_sketch(obj, indent="      ")
                elif hasattr(obj, "Shape") and not obj.Shape.isNull():
                    sh = obj.Shape
                    print(
                        f"      Shape: solids={len(sh.Solids)}, valid={sh.isValid()}, "
                        f"BBox={format_bbox(sh.BoundBox, bed)}"
                    )
        return 0
    finally:
        FreeCAD.closeDocument(doc.Name)


def inspect_step(path: Path, bed: tuple[float, float, float] | None, Part) -> int:
    shape = Part.read(str(path))
    print(f"File: {path} (STEP)")
    print(
        f"Shape: solids={len(shape.Solids)}, shells={len(shape.Shells)}, "
        f"valid={shape.isValid()}, volume={shape.Volume / 1000.0:.2f} cm^3"
    )
    print(f"BBox:  {format_bbox(shape.BoundBox, bed)}")
    if not shape.isValid():
        print("ALERT STEP shape failed Shape.isValid()")
    if len(shape.Solids) == 0:
        print("ALERT STEP contains no closed solids (only surfaces/wires)")
    return 0


def inspect_mesh(path: Path, bed: tuple[float, float, float] | None, Mesh) -> int:
    mesh = Mesh.Mesh(str(path))
    print(f"File: {path} (Mesh)")
    print(
        f"Mesh: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
        f"volume={mesh.Volume / 1000.0:.2f} cm^3"
    )
    print(f"BBox: {format_bbox(mesh.BoundBox, bed)}")
    checks = [
        ("non-manifold edges/verts", mesh.hasNonManifolds()),
        ("self-intersections", mesh.hasSelfIntersections()),
        ("non-uniform facet orientation", mesh.hasNonUniformOrientedFacets()),
        ("corrupted facets", mesh.hasCorruptedFacets()),
    ]
    alerts = [label for label, bad in checks if bad]
    if not mesh.isSolid():
        alerts.insert(0, "mesh is not a closed watertight solid")
    if alerts:
        for item in alerts:
            print(f"ALERT {item}")
    else:
        print("Mesh health: watertight, manifold, no self-intersections")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only diagnostic inspector for FreeCAD (.FCStd) and exported STEP/STL/3MF files."
    )
    parser.add_argument("path", type=Path, help="Path to .FCStd, .step/.stp, .stl, .3mf, or .obj file")
    parser.add_argument(
        "--bed",
        type=parse_bed,
        default=None,
        help="Optional printer build volume as X,Y,Z in mm (for example 320,320,300)",
    )
    args = parser.parse_args()

    path = args.path.expanduser().resolve()
    if not path.is_file():
        sys.stderr.write(f"error: file not found: {path}\n")
        return 2

    FreeCAD, Part, Mesh = _import_freecad()
    suffix = path.suffix.lower()
    if suffix == ".fcstd":
        return inspect_fcstd(path, args.bed, FreeCAD)
    if suffix in (".step", ".stp"):
        return inspect_step(path, args.bed, Part)
    if suffix in (".stl", ".3mf", ".obj"):
        return inspect_mesh(path, args.bed, Mesh)

    sys.stderr.write(f"error: unsupported extension '{suffix}' (expected .FCStd, .step/.stp, .stl, .3mf, .obj)\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
