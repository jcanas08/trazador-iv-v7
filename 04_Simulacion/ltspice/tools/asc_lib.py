"""Minimal LTspice .asc schematic builder with geometry checks.

Coordinates are LTspice mils (1/1000 inch), Y grows downward, 16-mil grid.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

SYM_ROOTS = [
    Path.home() / ".local/share/ltspice/lib/sym",
]
STOCK_PREFIX = {"Optos": "Optos"}

TRANSFORMS = {
    "R0":   lambda x, y: (x, y),
    "R90":  lambda x, y: (-y, x),
    "R180": lambda x, y: (-x, -y),
    "R270": lambda x, y: (y, -x),
    "M0":   lambda x, y: (-x, y),
    "M90":  lambda x, y: (y, x),
    "M180": lambda x, y: (x, -y),
    "M270": lambda x, y: (-y, -x),
}

INV_TRANSFORMS = {
    "R0":   lambda x, y: (x, y),
    "R90":  lambda x, y: (y, -x),
    "R180": lambda x, y: (-x, -y),
    "R270": lambda x, y: (-y, x),
    "M0":   lambda x, y: (-x, y),
    "M90":  lambda x, y: (y, x),
    "M180": lambda x, y: (x, -y),
    "M270": lambda x, y: (-y, -x),
}


def snap(v: float, grid: int = 16) -> int:
    return int(round(v / grid) * grid)


@dataclass
class SymDef:
    name: str
    pins: list[tuple[str, float, float]]  # pin name, dx, dy (R0)
    bbox: tuple[float, float, float, float]  # body drawing extents
    prefix: str = ""
    value: str = ""
    raw_name: str = ""

    @classmethod
    def load(cls, name: str, extra_dirs: list[Path] | None = None) -> "SymDef":
        rel = name.replace("\\\\", "/").replace("\\", "/")
        cands = []
        for d in (extra_dirs or []) + SYM_ROOTS:
            cands.append(Path(d) / (rel + ".asy"))
            cands.append(Path(d) / (rel.split("/")[-1] + ".asy"))
        path = next((p for p in cands if p.exists()), None)
        if path is None:
            raise FileNotFoundError(f"symbol {name!r} not found in {cands[:6]}")
        text = path.read_text(errors="replace").replace("\r\n", "\n")
        pins: list[dict] = []
        cur: dict | None = None
        xs: list[float] = []
        ys: list[float] = []
        prefix = ""
        value = ""
        for line in text.splitlines():
            t = line.split()
            if not t:
                continue
            if t[0] == "PIN":
                cur = {"x": float(t[1]), "y": float(t[2]), "name": "", "order": 99}
            elif t[0] == "PINATTR" and cur is not None:
                if t[1] == "PinName":
                    cur["name"] = t[2]
                elif t[1] == "SpiceOrder":
                    cur["order"] = int(t[2])
                    pins.append(cur)
                    cur = None
            elif t[0] in ("LINE", "RECTANGLE", "CIRCLE"):
                toks = [v for v in t[1:] if re.fullmatch(r"-?\d+(\.\d+)?", v)]
                nums = [float(v) for v in toks]
                if t[0] == "LINE" and len(nums) >= 4:
                    xs += [nums[0], nums[2]]
                    ys += [nums[1], nums[3]]
                elif t[0] == "RECTANGLE" and len(nums) >= 4:
                    xs += [nums[0], nums[2]]
                    ys += [nums[1], nums[3]]
                elif t[0] == "CIRCLE" and len(nums) >= 4:
                    xs += [nums[0], nums[2]]
                    ys += [nums[1], nums[3]]
            elif t[0] == "ARC" and len(t) >= 9:
                nums = [float(v) for v in t[1:] if re.fullmatch(r"-?\d+(\.\d+)?", v)]
                xs += nums[0:8:2]
                ys += nums[1:8:2]
            elif t[0] == "SYMATTR" and len(t) >= 3:
                if t[1] == "Prefix":
                    prefix = t[2]
                elif t[1] == "Value":
                    value = t[2]
        if not xs:
            xs = [-48, 48]
            ys = [-48, 48]
        pins.sort(key=lambda p: p["order"])
        return cls(name=name, pins=[(p["name"], p["x"], p["y"]) for p in pins],
                   bbox=(min(xs), min(ys), max(xs), max(ys)),
                   prefix=prefix, value=value, raw_name=path.stem)


@dataclass
class Part:
    sym: SymDef
    ref: str
    x: float
    y: float
    rot: str
    value: str | None
    attrs: dict[str, str] = field(default_factory=dict)
    windows: dict[str, tuple[float, float, str, int]] = field(default_factory=dict)

    def pin(self, name_or_index: str | int) -> tuple[float, float]:
        if isinstance(name_or_index, int):
            p = self.sym.pins[name_or_index]
        else:
            p = next(p for p in self.sym.pins if p[0] == name_or_index)
        dx, dy = TRANSFORMS[self.rot](p[1], p[2])
        return (self.x + dx, self.y + dy)

    @property
    def pins(self) -> dict[str, tuple[float, float]]:
        return {p[0]: self.pin(i) for i, p in enumerate(self.sym.pins)}

    def body_box(self) -> tuple[float, float, float, float]:
        x0, y0, x1, y1 = self.sym.bbox
        pts = [TRANSFORMS[self.rot](x, y) for x, y in
               [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]]
        xs = [self.x + p[0] for p in pts]
        ys = [self.y + p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))


@dataclass
class TextItem:
    x: float
    y: float
    s: str
    size: int = 2
    directive: bool = False
    justify: str = "Left"

    def box(self):
        # Calibrated from LTspice render: size 2 glyph ~ 9 mil high, ~6 mil wide.
        h = 11 * self.size / 2
        w = 6.2 * self.size / 2 * len(self.s)
        if self.justify == "Center":
            x0 = self.x - w / 2
        elif self.justify == "Right":
            x0 = self.x - w
        else:
            x0 = self.x
        return (x0, self.y - h * 0.75, x0 + w, self.y + h * 0.25)


class Sch:
    def __init__(self, extra_sym_dirs: list[Path] | None = None, title: str = ""):
        self.extra_sym_dirs = [Path(p) for p in (extra_sym_dirs or [])]
        self.parts: list[Part] = []
        self.wires: list[tuple[float, float, float, float]] = []
        self.flags: list[tuple[float, float, str]] = []
        self.texts: list[TextItem] = []
        self.title = title
        self._cache: dict[str, SymDef] = {}

    def symdef(self, name: str) -> SymDef:
        if name not in self._cache:
            self._cache[name] = SymDef.load(name, self.extra_sym_dirs)
        return self._cache[name]

    def part(self, sym: str, ref: str, x: float, y: float, rot: str = "R0",
             value: str | None = None, attrs: dict[str, str] | None = None,
             ref_at: tuple[float, float, str] | None = None,
             val_at: tuple[float, float, str] | None = None) -> Part:
        sd = self.symdef(sym)
        p = Part(sd, ref, snap(x), snap(y), rot, value, dict(attrs or {}))
        self.parts.append(p)
        if ref_at:
            p.windows["0"] = (ref_at[0], ref_at[1], ref_at[2], 2)
        if val_at:
            p.windows["3"] = (val_at[0], val_at[1], val_at[2], 2)
        return p

    def wire(self, *pts: tuple[float, float]) -> None:
        for a, b in zip(pts, pts[1:]):
            x1, y1 = snap(a[0]), snap(a[1])
            x2, y2 = snap(b[0]), snap(b[1])
            if x1 == x2 and y1 == y2:
                continue
            if x1 != x2 and y1 != y2:
                raise ValueError(f"non-orthogonal wire {(x1,y1)}->{(x2,y2)}")
            self.wires.append((x1, y1, x2, y2))

    def flag(self, at: tuple[float, float], name: str) -> None:
        self.flags.append((snap(at[0]), snap(at[1]), name))

    def text(self, x: float, y: float, s: str, directive: bool = False,
             size: int = 2, justify: str = "Left") -> None:
        self.texts.append(TextItem(snap(x), snap(y), s, size, directive, justify))

    def bbox(self) -> tuple[float, float, float, float]:
        xs: list[float] = []
        ys: list[float] = []
        for p in self.parts:
            b = p.body_box()
            xs += [b[0], b[2]]
            ys += [b[1], b[3]]
            for px, py in p.pins.values():
                xs.append(px)
                ys.append(py)
        for x1, y1, x2, y2 in self.wires:
            xs += [x1, x2]
            ys += [y1, y2]
        for x, y, _ in self.flags:
            xs.append(x)
            ys.append(y)
        for t in self.texts:
            b = t.box()
            xs += [b[0], b[2]]
            ys += [b[1], b[3]]
        return (min(xs), min(ys), max(xs), max(ys))

    def emit(self, path: Path) -> None:
        x0, y0, x1, y1 = self.bbox()
        # normalize to a 64-mil margin, preserving the 16-mil grid
        ox = snap(64 - x0, 16)
        oy = snap(64 - y0, 16)
        w = int(snap(x1 + ox + 64, 16))
        h = int(snap(y1 + oy + 64, 16))
        lines = ["Version 4.1", f"SHEET 1 {w} {h}"]
        for x1, y1, x2, y2 in self.wires:
            lines.append(f"WIRE {int(x1+ox)} {int(y1+oy)} {int(x2+ox)} {int(y2+oy)}")
        for x, y, n in self.flags:
            lines.append(f"FLAG {int(x+ox)} {int(y+oy)} {n}")
        for p in self.parts:
            lines.append(f"SYMBOL {p.sym.name} {int(p.x+ox)} {int(p.y+oy)} {p.rot}")
            inv = INV_TRANSFORMS[p.rot]
            for key in ("0", "3", "123", "39"):
                if key in p.windows:
                    dx, dy, just, size = p.windows[key]
                    lx, ly = inv(dx, dy)
                    lines.append(f"WINDOW {key} {int(lx)} {int(ly)} {just} {size}")
            lines.append(f"SYMATTR InstName {p.ref}")
            if p.value is not None:
                lines.append(f"SYMATTR Value {p.value}")
            for k, v in p.attrs.items():
                lines.append(f"SYMATTR {k} {v}")
        for t in self.texts:
            prefix = "!" if t.directive else ";"
            lines.append(f"TEXT {int(t.x+ox)} {int(t.y+oy)} {t.justify} {t.size} {prefix}{t.s}")
        Path(path).write_text("\n".join(lines) + "\n", encoding="cp1252", errors="replace")

    # ---------- geometry / connectivity ----------

    def all_pins(self) -> list[tuple[str, str, float, float]]:
        out = []
        for p in self.parts:
            for name, (x, y) in p.pins.items():
                out.append((p.ref, name, x, y))
        return out

    def lint(self) -> list[str]:
        issues: list[str] = []
        # body overlaps
        for i, a in enumerate(self.parts):
            ax0, ay0, ax1, ay1 = a.body_box()
            for b in self.parts[i + 1:]:
                bx0, by0, bx1, by1 = b.body_box()
                ix = min(ax1, bx1) - max(ax0, bx0)
                iy = min(ay1, by1) - max(ay0, by0)
                if ix > 4 and iy > 4:
                    issues.append(f"body overlap {a.ref} & {b.ref} ({ix:.0f}x{iy:.0f} mil)")
        # wires through bodies (ignore its own pins' 8-mil entry)
        for (x1, y1, x2, y2) in self.wires:
            seg = (x1, y1, x2, y2)
            for p in self.parts:
                bx0, by0, bx1, by1 = p.body_box()
                if _seg_enters_box(seg, (bx0 - 2, by0 - 2, bx1 + 2, by1 + 2), 10):
                    issues.append(f"wire {seg} crosses body of {p.ref}")
        # dangling wire ends
        pinpts = [(x, y) for _, _, x, y in self.all_pins()]
        flagpts = [(x, y) for x, y, _ in self.flags]
        for i, seg in enumerate(self.wires):
            for (x, y) in [(seg[0], seg[1]), (seg[2], seg[3])]:
                if _dist_point((x, y), pinpts) <= 1 or _dist_point((x, y), flagpts) <= 1:
                    continue
                if any(j != i and _point_on_seg((x, y), s) for j, s in enumerate(self.wires)):
                    continue
                issues.append(f"dangling wire end at ({x:.0f},{y:.0f})")
        # text vs anything
        items = list(self.texts)
        for p in self.parts:
            for key in ("0", "3"):
                if key in p.windows:
                    dx, dy, just, size = p.windows[key]
                    s = p.ref if key == "0" else (p.value or "")
                    items.append(TextItem(p.x + dx, p.y + dy, s, size, False, just))
        for i, t in enumerate(items):
            tb = t.box()
            for p in self.parts:
                bb = p.body_box()
                if _box_overlap(tb, bb, pad=-2):
                    issues.append(f"text {t.s[:24]!r} over body of {p.ref}")
            for j, u in enumerate(items):
                if j <= i:
                    continue
                if _box_overlap(t.box(), u.box(), pad=2):
                    issues.append(f"text overlap {t.s[:18]!r} & {u.s[:18]!r}")
            for (x1, y1, x2, y2) in self.wires:
                if _box_overlap(tb, (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), pad=-1):
                    issues.append(f"text {t.s[:24]!r} over wire {(x1,y1,x2,y2)}")
        return issues


def _box_overlap(a, b, pad=0.0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0]
                or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def _point_on_seg(pt, seg):
    x, y = pt
    x1, y1, x2, y2 = seg
    if x1 == x2:
        return abs(x - x1) <= 1 and min(y1, y2) - 1 <= y <= max(y1, y2) + 1
    if y1 == y2:
        return abs(y - y1) <= 1 and min(x1, x2) - 1 <= x <= max(x1, x2) + 1
    return False


def _dist_point(pt, pts):
    return min((math.hypot(pt[0] - x, pt[1] - y) for x, y in pts), default=1e9)


def _seg_enters_box(seg, box, margin=8.0):
    x1, y1, x2, y2 = seg
    bx0, by0, bx1, by1 = box
    # sample the segment; entering by more than margin inside the box counts
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) // 4) + 1)
    for i in range(1, n):
        t = i / n
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        if bx0 + margin < x < bx1 - margin and by0 + margin < y < by1 - margin:
            return True
    return False
