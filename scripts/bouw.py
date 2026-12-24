"""
Bouwt het model Conferentiewoning Sterkamp (latere situatie, nr. 115) -> output/sterkamp_ruw.glb.

Draait alle bouwstappen in scripts/stappen/sNN_*.py op volgorde (of een selectie) en schrijft per
stap een rapport naar rapporten/sNN.json (status per detailnummer, aannames, driehoeken).
Zolang er geen stap 05 (dak) is, komt er een eenvoudig placeholder-dak uit de afspraken in.

Gebruik:
  .venv/bin/python scripts/bouw.py                     # alles
  .venv/bin/python scripts/bouw.py --stappen 01,02,03  # selectie
  .venv/bin/python scripts/bouw.py --zonder-dak        # dak weglaten (kijken in het interieur)
  # subagent (parallel werken): eigen uitvoer, alleen de basis + de eigen stap
  .venv/bin/python scripts/bouw.py --stappen 01,02,03,07 --uit output/s07/sterkamp.glb --rapporten output/s07/rapporten
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "stappen"))
import kern  # noqa: E402

ROOT = kern.ROOT


def placeholder_dak(m: kern.Model):
    d = kern.A["dak_hoofdgebouw"]
    ov = d["overstek"]
    tan = (d["nok"]["z"] - d["dakvlak_bovenkant_dakrand"]) / (kern.BY / 2 + ov)
    hoofd = kern.convex_schilddak(box(-ov, -ov, kern.BX + ov, kern.BY + ov), d["dakvlak_bovenkant_dakrand"], tan,
                                  d["nok"]["z"], d["boeiboord"]["onderkant"])
    u = kern.A["uitbouw"]
    hoofd = kern.verschil(hoofd, [kern.blok(u["x"][0], u["x"][1], kern.BY, kern.BY + 1, 2.0, 3.2)])
    m.add(hoofd, "S05_PLACEHOLDER_Dak_Hoofdgebouw", "placeholder_dak")
    fp = kern.footprint_uitbouw().buffer(ov, join_style=2).intersection(box(-5, d["nok"]["y"], 30, 30))
    goot = kern.PEIL["goot_uitbouw"]
    ub = kern.convex_schilddak(fp, goot + d["boeiboord"]["hoogte"], tan, d["nok"]["z"], goot,
                               zonder_helling=lambda a, b: abs(a[1] - d["nok"]["y"]) < 1e-6 and abs(b[1] - d["nok"]["y"]) < 1e-6)
    m.add(ub, "S05_PLACEHOLDER_Dak_Uitbouw", "placeholder_dak")
    m.aanname("PLACEHOLDER: massieve daken rechtstreeks uit de afspraken, tot stap 05 is gebouwd", ())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stappen", help="komma-gescheiden stapnummers, bijv. 01,02,03")
    ap.add_argument("--uit", default=str(ROOT / "output" / "sterkamp_ruw.glb"))
    ap.add_argument("--zonder-dak", action="store_true")
    ap.add_argument("--rapporten", default=str(ROOT / "rapporten"), help="map voor de stap-rapporten")
    args = ap.parse_args()
    keuze = set(args.stappen.split(",")) if args.stappen else None

    modules = []
    for f in sorted((ROOT / "scripts" / "stappen").glob("s[0-9][0-9]_*.py")):
        if keuze is not None and f.stem[1:3] not in keuze:
            continue                     # niet importeren: een andere stap kan halverwege zijn
        modules.append(importlib.import_module(f.stem))

    m = kern.Model()
    for mod in modules:
        m.begin_stap(mod.STAP, mod.TITEL)
        mod.bouw(m)
    if not args.zonder_dak and not any(mod.STAP == "05" for mod in modules) and (keuze is None or "05" in keuze or "02" in keuze):
        m.begin_stap("05", "Dak (PLACEHOLDER uit de afspraken)")
        placeholder_dak(m)
        m.rapporten["05"]["placeholder"] = True

    out = Path(args.uit)
    out.parent.mkdir(parents=True, exist_ok=True)
    m.scene.export(out, include_normals=True)
    o = kern.A["assenstelsel"]
    extras = {
        "titel": "Conferentiewoning Sterkamp, Ommen - reconstructie latere situatie (nr. 115)",
        "assen": "+X=oost, +Y=omhoog, -Z=noord (glTF, meters) - TIJDELIJKE orientatie: voorgevel op het zuiden",
        "anker_intern": o["anker"], "anker_wgs84": o["anker_wgs84"], "orientatie": o["orientatie"],
        "hoogte_nul": "vloerpeil P (bovenkant vloer)",
        "bronnen": ["Plan Hut 46 Sterkamp Ommen, mei 1933 (p1)", "Conf. woning nr. 115, 1:100 (p2)",
                    "ansichtkaarten Conferentiewoning (p3, p4)", "latere kleurenfoto (p5)"],
        "stappen": {k: v["titel"] for k, v in m.rapporten.items()},
    }
    kern.inject_extras(out, extras, m.node_extras)
    kern.add_tangents(out)
    kern.compact_glb(out)

    rap = Path(args.rapporten)
    rap.mkdir(parents=True, exist_ok=True)
    print(f"{'stap':5s}{'titel':40s}{'driehoeken':>11s}{'budget':>9s}  details")
    budget = kern.A["driehoekbudget"]["per_stap"]
    for k, r in sorted(m.rapporten.items()):
        (rap / f"s{k}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
        tel = {}
        for d in r["details"].values():
            tel[d["status"]] = tel.get(d["status"], 0) + 1
        b = budget.get(k, 0)
        let = " !" if b and r["driehoeken"] > b else ""
        print(f"{k:5s}{r['titel'][:39]:40s}{r['driehoeken']:>11d}{b:>9d}{let}  {tel}")
    print(f"Geschreven: {out} ({out.stat().st_size / 1024:.0f} kB, {m.driehoeken()} driehoeken, "
          f"{len(m.scene.geometry)} onderdelen)")


if __name__ == "__main__":
    main()
