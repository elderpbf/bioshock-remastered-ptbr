"""Build the source for the clean-room translation: every text the game shows, with no fan text in it.

    python -P clean/source.py   ->  work/clean/source.jsonl

One unit per line: {id, file, sec, key, idx, src, en, esp, fra}. Struct arrays ((..),(..)) are split
into one unit per element. Files and keys come from 2K's bundles only:
- stock: every key of the current English bundle (en from it);
- extra: files the English bundle lacks but 2K's German bundle has. Their English is taken from
  ConfigINI (quests and other config text) or ShockGame.U (two fixed quest messages); where neither
  has it, the unit carries 2K's official Spanish and French instead (src = "esp+fra").
The fan bundle is never opened here.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import lbf

GAME = "C:/Program Files (x86)/Steam/steamapps/common/BioShock Remastered/ContentBaked/pc/"
STOCK = os.path.join(ROOT, "backup", "stock-2026-12-10")
OUT = os.path.join(ROOT, "work", "clean")
SEP = re.compile(r"\),\s*\(")
# The German bundle gives one value per section for these; ShockGame.U holds the English pair.
FIXED = {"completemessage": '"Goal Completed"', "objectivemessage": '"Objective Completed"'}
# Never shown to a PC player: editor tools, the console UI (gui is the PC one), the launcher, and the
# lore items, which ConfigINI carries and tools/narrative.py already translates from English.
SKIP = {"editor", "unrealed", "scriptcompiler", "gui_main", "launcher", "narrativecollectible", "narrativecollectibles"}


def keys(text, multi=False):
    sec, out = None, {}
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"\[(.+)\]$", s)
        if m:
            sec = m.group(1).lower()
        elif "=" in s and sec is not None and not s.startswith(";"):
            k, v = s.split("=", 1)
            k = k.strip().lower()
            if multi and (sec, k) in out:
                out[(sec, k)].append(v.strip())
            else:
                out[(sec, k)] = [v.strip()] if multi else v.strip()
    return out


def bundle(path, ext):
    return {n.lower()[: -len(ext)]: keys(lbf.decode(d)) for n, d in lbf.read(path)}


def elements(v):
    if v and v.startswith("((") and v.endswith("))"):
        return SEP.split(v[2:-2])
    return None


def config_english():
    out = {}
    for _, d in lbf.read(os.path.join(STOCK, "ConfigINI.IBF")):
        for k, vals in keys(lbf.decode(d), multi=True).items():
            # a repeated key (QuestHints) is one array in the .int form
            out[k] = vals[0] if len(vals) == 1 else "((" + "),(".join(v.strip("()") for v in vals) + "))"
    return out


def quote(v):
    return v if v.startswith(("\"", "(")) or v == "" else '"%s"' % v


def units(file, sec, key, src, en, esp, fra):
    split = [elements(v) for v in (en, esp, fra)]
    lens = {len(s) for s in split if s is not None}
    if lens and len(lens) == 1 and all(s is not None for v, s in zip((en, esp, fra), split) if v is not None):
        n = lens.pop()
        pick = lambda s, i: s[i] if s else None
        return [dict(file=file, sec=sec, key=key, idx=i, src=src, en=pick(split[0], i),
                     esp=pick(split[1], i), fra=pick(split[2], i)) for i in range(n)]
    return [dict(file=file, sec=sec, key=key, idx=None, src=src, en=en, esp=esp, fra=fra)]


def main():
    en_b = bundle(os.path.join(STOCK, "Localizedint.lbf"), ".int")
    de_b = bundle(GAME + "Localizeddeu.lbf", ".deu")
    es_b = bundle(GAME + "Localizedesp.lbf", ".esp")
    fr_b = bundle(GAME + "Localizedfra.lbf", ".fra")
    cfg = config_english()
    out, tally = [], {}
    for f, kv in en_b.items():
        if f in SKIP:
            continue
        for (sec, key), v in kv.items():
            out += units(f, sec, key, "en", v, None, None)
    for f, kv in de_b.items():
        if f in en_b or f in SKIP:
            continue
        for (sec, key) in kv:
            if key in FIXED:
                out += units(f, sec, key, "en", FIXED[key], None, None)
            elif (sec, key) in cfg:
                out += units(f, sec, key, "en", quote(cfg[(sec, key)]), None, None)
            else:
                es, fr = es_b.get(f, {}).get((sec, key)), fr_b.get(f, {}).get((sec, key))
                if es is None and fr is None:
                    tally["dropped"] = tally.get("dropped", 0) + 1
                    continue
                out += units(f, sec, key, "esp+fra", None, es, fr)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "source.jsonl"), "w", encoding="utf-8") as fh:
        for n, u in enumerate(out):
            u["id"] = n
            fh.write(json.dumps(u, ensure_ascii=False) + "\n")
    for u in out:
        tally[u["src"]] = tally.get(u["src"], 0) + 1
    print("units:", len(out), tally, "files:", len(en_b), "+", len([f for f in de_b if f not in en_b]))


if __name__ == "__main__":
    main()
