"""Write the PT Lore Items (newspapers and journals) into the game's config bundle.

    python -P tools/narrative.py          # game closed
    python -P tools/narrative.py --dry    # only report what would change

The Legacy Edition update (2026-12-10) keeps these texts in NarrativeCollectible.ini inside
ContentBaked\\pc\\ConfigINI.IBF (same container format as Localizedint.lbf), English only.
Always starts from the stock copy in backup/stock-2026-12-10, saved on the first run.
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lbf

ROOT = os.path.join(HERE, "..")
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\BioShock Remastered\ContentBaked\pc\ConfigINI.IBF"
STOCK = os.path.join(ROOT, "backup", "stock-2026-12-10", "ConfigINI.IBF")
TARGET = "NarrativeCollectible.ini"


def translate(text, pt):
    every = pt["_all_items"]
    out, sec, done = [], None, set()
    for line in text.split("\r\n"):
        m = re.match(r"\[(.+)\]$", line.strip())
        if m:
            sec = m.group(1)
        elif "=" in line and not line.startswith(";"):
            key, val = line.split("=", 1)
            if sec in pt and key in pt[sec]:
                line = key + "=" + pt[sec][key]; done.add((sec, key))
            elif sec and sec.startswith("NarrativeCollectibles.") and key in every and val in every[key]:
                line = key + "=" + every[key][val]
        out.append(line)
    want = {(s, k) for s, f in pt.items() if not s.startswith("_") for k in f}
    if want - done:
        raise SystemExit("not found in the stock file: %s" % sorted(want - done))
    return "\r\n".join(out), len(done)


def main():
    if not os.path.exists(STOCK):
        os.makedirs(os.path.dirname(STOCK), exist_ok=True)
        shutil.copyfile(GAME, STOCK)
        print("stock copy saved:", STOCK)
    pt = json.load(open(os.path.join(HERE, "narrative_pt.json"), encoding="utf-8"))
    entries, hit = [], 0
    for name, data in lbf.read(STOCK):
        if name == TARGET:
            if data[:2] == b"\xff\xfe":
                raise SystemExit("unexpected UTF-16 " + TARGET)
            text, hit = translate(data.decode("cp1252"), pt)
            data = text.encode("cp1252")
        entries.append((name, data))
    if not hit:
        raise SystemExit(TARGET + " not in the bundle")
    print("fields translated:", hit)
    if "--dry" not in sys.argv:
        lbf.write(GAME, entries)
        print("written:", GAME)


if __name__ == "__main__":
    main()
