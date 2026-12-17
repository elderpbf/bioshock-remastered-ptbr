"""Zip both clean variants for a direct download: no installer, the game's own text files plus INSTALAR.bat, which copies one variant into the game.

    python -P clean/package.py   ->  work/clean/dist/BioShock-Remastered-PTBR.zip

Each variant folder mirrors the game folder (ContentBaked/pc/...), so installing is copying it over
the game; Steam's "Verify integrity of game files" undoes it. ConfigINI.IBF carries the Lore Items. The read-me is clean/LEIA-ME.txt.
"""
import json, os, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, HERE)
import lbf, narrative, names_en
WORK = os.path.join(HERE, "..", "work", "clean")
VARIANTS = {"pt": "Nomes traduzidos (Paizao, Irmazinha, Enxertado...)", "en": "Nomes originais (Big Daddy, Little Sister, Splicer...)"}


def lore_items(names):
    """ConfigINI.IBF with the Lore Items in Portuguese (tools/narrative_pt.json, translated from English)."""
    pt = json.load(open(os.path.join(narrative.HERE, "narrative_pt.json"), encoding="utf-8"))
    swap = lambda v: {k: swap(x) for k, x in v.items()} if isinstance(v, dict) else names_en.transform(v)
    if names == "en":
        pt = swap(pt)
    entries = []
    for name, data in lbf.read(narrative.STOCK):
        if name == narrative.TARGET:
            data = narrative.translate(data.decode("cp1252"), pt)[0].encode("cp1252")
        entries.append((name, data))
    out = os.path.join(WORK, "out", names + "-names", "ConfigINI.IBF")
    lbf.write(out, entries)
    return out


def main():
    dist = os.path.join(WORK, "dist")
    os.makedirs(dist, exist_ok=True)
    path = os.path.join(dist, "BioShock-Remastered-PTBR.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(HERE, "LEIA-ME.txt"), "LEIA-ME.txt")
        z.write(os.path.join(HERE, "INSTALAR.bat"), "INSTALAR.bat")
        # Windows PowerShell 5.1 reads a .ps1 without BOM as ANSI and garbles the accents
        z.writestr("instalar.ps1", b"\xef\xbb\xbf" + open(os.path.join(HERE, "instalar.ps1"), "rb").read().lstrip(b"\xef\xbb\xbf"))
        for names, folder in VARIANTS.items():
            subprocess.run([sys.executable, "-P", os.path.join(HERE, "build.py")] + (["--names", "en"] if names == "en" else []), check=True)
            out = os.path.join(WORK, "out", names + "-names")
            z.write(os.path.join(out, "Localizedint.lbf"), "%s/ContentBaked/pc/Localizedint.lbf" % folder)
            z.write(lore_items(names), "%s/ContentBaked/pc/ConfigINI.IBF" % folder)
            for f in sorted(os.listdir(os.path.join(out, "BinkMovies"))):
                if f.endswith(".srt"):
                    z.write(os.path.join(out, "BinkMovies", f), "%s/ContentBaked/pc/BinkMovies/%s" % (folder, f))
    print(path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
