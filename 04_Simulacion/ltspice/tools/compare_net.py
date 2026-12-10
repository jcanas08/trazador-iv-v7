"""Compare two LTspice netlists up to a bijection of auto-generated node names.

Element names, values and pin order must match exactly; explicit net labels
(0, g1, src, ...) are preferred anchors.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

NODE_COUNT = {"R": 2, "C": 2, "L": 2, "V": 2, "I": 2, "D": 2, "B": 2,
              "M": 4, "Q": 4, "S": 4, "J": 3, "E": 4, "G": 4, "F": 2, "H": 2}
SUBCKT_PINS = {"PC817": 4, "PANELSOLAR": 2, "BUCK_LMR": 3, "AMC3301": 2,
               "IRFP4568PBF": 3, "IRF540NPBF": 3, "IRF530": 3}


def norm_value(v: str) -> str:
    v = v.strip()
    v = v.replace("Âµ", "u").replace("µ", "u").replace("μ", "u")
    v = re.sub(r"\s+;.*$", "", v)
    v = re.sub(r"\s+", " ", v)
    return v


def parse(path: Path):
    elements: dict[str, tuple[list[str], str]] = {}
    directives: list[str] = []
    for raw in path.read_text(errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("*"):
            continue
        if line.startswith("."):
            low = line.lower()
            if low.startswith((".lib", ".backanno", ".end", ".include")):
                continue
            directives.append(norm_value(line))
            continue
        # strip LTspice instance marker X§U1 -> XU1? keep normalized name
        toks = line.split()
        name = toks[0].replace("§", "")
        prefix = name[0].upper()
        if prefix == "X":
            model_idx = None
            for i, t in enumerate(toks[1:], start=1):
                if t.upper() in SUBCKT_PINS or t.split("=")[0].upper() in SUBCKT_PINS:
                    model_idx = i
                    break
            if model_idx is None:
                # last token that is not param=value
                for i in range(len(toks) - 1, 0, -1):
                    if "=" not in toks[i]:
                        model_idx = i
                        break
            nodes = toks[1:model_idx]
            value = " ".join(toks[model_idx:])
        else:
            n = NODE_COUNT.get(prefix, 2)
            nodes = toks[1:1 + n]
            value = " ".join(toks[1 + n:])
        elements[name.upper()] = (nodes, norm_value(value))
    return elements, directives


def compare(a: Path, b: Path) -> tuple[bool, list[str]]:
    ea, da = parse(a)
    eb, db = parse(b)
    issues: list[str] = []
    if set(ea) != set(eb):
        issues.append(f"element set differs: only A={sorted(set(ea)-set(eb))}, only B={sorted(set(eb)-set(ea))}")
    mapping: dict[str, str] = {}
    rev: dict[str, str] = {}

    def bind(x: str, y: str) -> bool:
        x, y = x.upper(), y.upper()
        if x in mapping and mapping[x] != y:
            return False
        if y in rev and rev[y] != x:
            return False
        mapping[x] = y
        rev[y] = x
        return True

    for name in sorted(set(ea) & set(eb)):
        na, va = ea[name]
        nb, vb = eb[name]
        if len(na) != len(nb):
            issues.append(f"{name}: node count {len(na)} vs {len(nb)}")
            continue
        if va != vb:
            issues.append(f"{name}: value {va!r} vs {vb!r}")
        # R, C and L are symmetric: allow the reversed orientation
        tries = [list(zip(na, nb))]
        if name[0] in "RCL" and len(na) == 2:
            tries.append(list(zip(na, reversed(nb))))
        def score(pairs):
            sc = 0
            for x, y in pairs:
                if x.upper() == y.upper():
                    sc += 3
                if x == "0" and y == "0":
                    sc += 5
            return sc
        tries.sort(key=score, reverse=True)
        ok_bind = False
        snapshot = (dict(mapping), dict(rev))
        for pairs in tries:
            mapping.clear(); rev.clear(); mapping.update(snapshot[0]); rev.update(snapshot[1])
            if all(bind(x, y) for x, y in pairs):
                ok_bind = True
                break
        if not ok_bind:
            mapping.clear(); rev.clear(); mapping.update(snapshot[0]); rev.update(snapshot[1])
            issues.append(f"{name}: node order not mappable {na} vs {nb}")
    if da != db:
        issues.append(f"directives differ: only A={sorted(set(da)-set(db))}, only B={sorted(set(db)-set(da))}")
    return not issues, issues


if __name__ == "__main__":
    ok, issues = compare(Path(sys.argv[1]), Path(sys.argv[2]))
    print("EQUIVALENT" if ok else "DIFFERENCES")
    for i in issues:
        print(" -", i)
    sys.exit(0 if ok else 1)
