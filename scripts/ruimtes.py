"""
Ruimtelijst uit het GLB: alle nodes met extras.type == 'ruimte' (gemaakt met kern.Model.ruimte) en de
deuren (extras.type == 'deur'), als JSON naast de oplevering.

Gebruik: .venv/bin/python scripts/ruimtes.py <model.glb> <uit.json>
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern  # noqa: E402


def lees_json(pad: Path) -> dict:
    data = pad.read_bytes()
    _, _, _ = struct.unpack("<III", data[:12])
    lengte, soort = struct.unpack("<II", data[12:20])
    assert soort == 0x4E4F534A
    return json.loads(data[20:20 + lengte])


def main():
    glb, uit = Path(sys.argv[1]), Path(sys.argv[2])
    j = lees_json(glb)
    ruimtes, deuren = [], []
    for n in j.get("nodes", []):
        x = n.get("extras") or {}
        if x.get("type") == "ruimte":
            ruimtes.append({"node": n["name"], **{k: v for k, v in x.items() if k != "type"}})
        elif x.get("type") == "deur":
            deuren.append({"node": n["name"], "scharnier": x.get("scharnier"), "breedte": x.get("breedte")})
    A = kern.A
    doc = {
        "gebouw": "Conferentiewoning Sterkamp (nr. 115), Ommen",
        "assen": "glTF, meters, +Y omhoog; oorsprong = midden hoofdvolume op vloerpeil P; +X = rechts gezien vanaf de "
                 "veranda, voorgevel (veranda) wijst naar +Z. Orientatie TIJDELIJK: +Z = zuid, -Z = noord.",
        "assenstelsel": A.get("assenstelsel"),
        "ruimtes": sorted(ruimtes, key=lambda r: r["node"]),
        "deuren": sorted(deuren, key=lambda d: d["node"]),
    }
    uit.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"{uit}: {len(ruimtes)} ruimtes, {len(deuren)} deuren")


if __name__ == "__main__":
    main()
