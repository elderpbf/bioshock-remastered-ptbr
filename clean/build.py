"""Assemble the clean translation into game files, from 2K's files only.

    python -P clean/build.py              ->  work/clean/out/pt-names/   (names translated: Paizão, Enxertado)
    python -P clean/build.py --names en   ->  work/clean/out/en-names/   (the game's names: Big Daddy, Splicer)
Each holds Localizedint.lbf and BinkMovies/*.srt.

Base: the English stock bundle (stock-2026-12-10) and the stock commentary subtitles. Files the English
bundle lacks are rebuilt from the section and key layout of 2K's German bundle. Every value comes from
work/clean/pt/*.jsonl; a string with no translation keeps its source text and is counted, loudly.
The fan bundle is never read here.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WORK = os.path.join(ROOT, "work", "clean")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import game, lbf
sys.path.insert(0, HERE)
import names_en

STOCK = os.path.join(ROOT, "backup", "stock-2026-12-10", "Localizedint.lbf")
SRT = os.path.join(ROOT, "backup", "stock", "BinkMovies")
SEP = re.compile(r"(\),\s*\()")
# The English bundle keeps these menu texts in sections the screens never read, so they show the movie's
# own English. 2K's other languages repeat them in the section on the left; so do we.
MIRROR = {
    "pausepc": {"collectibles": r"acquirecollectibles\w+|buttoninvestigate",
                "accountlink": r"account(enteractivationcode|linkor|linktitle|openlink|scanqrcode)|userconfirmationbody",
                "promopopup": r"accountlinkingbody|dlcskinsinstruction|newslettersignupbody|promopopupbutton\w+",
                "dlcskins": r"dlcweaponskin[123]|pausescreendlcskins(body)?",
                "promopanel": r"promopanel(button|title)",
                "pause": r"huddeletesave(no|yes)"},
    "ingamemanual": {"collectibles": r"manualcollectiblestext"},
    "genebankpc": {"plasmidequipstation": r"description(combat|engineering|physical|plasmids)[12]?(pc|controller)"},
    "hudpc": {"hudradial": r"new\w+|(eve|health)textbox|textboxnewslot|eveupgraded|healthupgrade|hacksuccessful|plasmidreplacement"},
}


def translations(names):
    pt = {}
    for p in glob.glob(os.path.join(WORK, "pt", "*.jsonl")):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                pt[o["sid"]] = names_en.transform(o["pt"]) if names == "en" else o["pt"]
    return pt


def value(old, units, pt, missing):
    def text(u):
        if u["sid"] in pt:
            return pt[u["sid"]]
        missing.append(u["sid"])
        return u["en"] if u["en"] is not None else u["esp"]
    if units[0]["idx"] is None:
        return text(units[0])
    if old and old.startswith("((") and old.endswith("))"):
        parts = SEP.split(old[2:-2])
        for u in units:
            parts[2 * u["idx"]] = text(u)
        return "((" + "".join(parts) + "))"
    return "((" + "),(".join(text(u) for u in sorted(units, key=lambda u: u["idx"])) + "))"


def patch(text, by_key, pt, missing, keep_unknown):
    out, sec = [], None
    last = {}
    lines = text.splitlines(keepends=True)
    for n, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].lower()
        elif "=" in s and sec and not s.startswith(";"):
            last[(sec, s.split("=", 1)[0].strip().lower())] = n
    sec = None
    for n, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].lower()
            out.append(line)
        elif "=" in s and sec and not s.startswith(";"):
            k = (sec, s.split("=", 1)[0].strip().lower())
            if k in by_key and last[k] == n:
                body = line.rstrip("\r\n")
                lead = body.split("=", 1)[0]
                out.append(lead + "=" + value(body.split("=", 1)[1].strip(), by_key[k], pt, missing) + line[len(body):])
            elif keep_unknown:
                out.append(line)
        elif keep_unknown or not s.startswith(";"):
            out.append(line)
    return "".join(out)


def mirror(text):
    """Gui.int with the MIRROR keys copied into the sections the screens read."""
    lines, secs, sec = text.splitlines(keepends=True), {}, None
    for n, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].lower()
            secs.setdefault(sec, {"at": n, "keys": {}})
        elif "=" in s and sec and not s.startswith(";"):
            secs[sec]["keys"][s.split("=", 1)[0].strip().lower()] = line.rstrip("\r\n")
    for target, sources in MIRROR.items():
        add = [line + "\r\n" for source, keys in sources.items() for k, line in secs[source]["keys"].items()
               if re.fullmatch(keys, k) and k not in secs[target]["keys"]]
        lines[secs[target]["at"]] += "".join(add)
    return "".join(lines)


def utf16(text):
    return b"\xff\xfe" + text.encode("utf-16le")


def main():
    names = "en" if "--names" in sys.argv and sys.argv[sys.argv.index("--names") + 1] == "en" else "pt"
    OUT = os.path.join(WORK, "out", names + "-names")
    pt = translations(names)
    units = [json.loads(l) for l in open(os.path.join(WORK, "units.jsonl"), encoding="utf-8")]
    per_file = {}
    for u in units:
        per_file.setdefault(u["file"], {}).setdefault((u["sec"], u["key"]), []).append(u)
    missing, entries = [], []
    for name, data in lbf.read(STOCK):
        f = name.lower()[:-4]
        mine = per_file.pop(f, None)
        new = patch(lbf.decode(data), mine, pt, missing, True) if mine else None
        entries.append((name, utf16(mirror(new) if f == "gui" else new) if mine else data))
    for name, data in lbf.read(os.path.join(game.PC, "Localizeddeu.lbf")):
        f = name.lower()[:-4]
        mine = per_file.pop(f, None)
        if mine:
            entries.append((name[:-4] + ".int", utf16(patch(lbf.decode(data), mine, pt, missing, False))))
    if per_file:
        raise SystemExit("units for files found in neither bundle: %s" % sorted(per_file))
    os.makedirs(os.path.join(OUT, "BinkMovies"), exist_ok=True)
    lbf.write(os.path.join(OUT, "Localizedint.lbf"), entries)
    vids = {}
    for line in open(os.path.join(WORK, "videos.jsonl"), encoding="utf-8"):
        o = json.loads(line)
        vids.setdefault(o["file"], {})[o["key"]] = o
    for name, blocks in vids.items():
        raw = open(os.path.join(SRT, name), "rb").read()
        text = raw[2:].decode("utf-16le") if raw[:2] == b"\xff\xfe" else raw.decode("utf-8-sig")
        nl = "\r\n" if "\r\n" in text else "\n"
        parts = re.split(r"(\r?\n\s*\r?\n)", text)
        for b in range(0, len(parts), 2):
            lines = parts[b].splitlines()
            if len(lines) >= 3 and lines[0].strip() in blocks:
                o = blocks[lines[0].strip()]
                if o["sid"] not in pt:
                    missing.append(o["sid"])
                parts[b] = nl.join(lines[:2]) + nl + pt.get(o["sid"], o["en"]).replace("\n", nl)
        open(os.path.join(OUT, "BinkMovies", name), "wb").write(utf16("".join(parts)))
    # Videos English players get no subtitles for (opening, endings, plasmid ads): our own transcription,
    # timed by 2K's Chinese subtitles, written straight in Portuguese.
    for name, blocks in json.load(open(os.path.join(WORK, "extra_srt.json"), encoding="utf-8")).items():
        text = "\r\n\r\n".join("%d\r\n%s --> %s\r\n%s" % (i + 1, a, b, (names_en.transform(t) if names == "en" else t).replace("\n", "\r\n"))
                               for i, (a, b, t) in enumerate(blocks)) + "\r\n"
        open(os.path.join(OUT, "BinkMovies", name), "wb").write(utf16(text))
        vids[name] = blocks
    print("files:", len(entries), "videos:", len(vids), "strings translated:", len(pt),
          "units left in source language:", len(missing))
    if missing:
        print("first missing sids:", sorted(set(missing))[:20])


if __name__ == "__main__":
    main()
