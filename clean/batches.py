"""Group the clean source into unique strings and cut them into translator batches.

    python -P clean/batches.py   ->  work/clean/strings.jsonl, work/clean/batches/NN.jsonl

A string repeated in many keys is translated once. Each string: {sid, en, esp, fra, where}, where
`where` names one key it comes from, as context. Dialogue goes in smaller batches than menu text,
because long subtitle batches degrade toward the end.
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work", "clean")
SIZE = {"sub": 400, "ui": 1000, "esp+fra": 750}  # upper bounds; batches of a kind are cut even


def main():
    units = [json.loads(l) for l in open(os.path.join(WORK, "source.jsonl"), encoding="utf-8")]
    strings, by_text = [], {}
    for u in units:
        text = (u["en"], u["esp"], u["fra"])
        if text not in by_text:
            kind = "esp+fra" if u["src"] != "en" else ("sub" if u["sec"] == "subtitlemanager" else "ui")
            by_text[text] = len(strings)
            strings.append(dict(sid=len(strings), kind=kind, en=u["en"], esp=u["esp"], fra=u["fra"],
                                where="%s [%s] %s" % (u["file"], u["sec"], u["key"])))
        u["sid"] = by_text[text]
    with open(os.path.join(WORK, "strings.jsonl"), "w", encoding="utf-8") as f:
        for s in strings:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    with open(os.path.join(WORK, "units.jsonl"), "w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    bdir = os.path.join(WORK, "batches")
    shutil.rmtree(bdir, ignore_errors=True)
    os.makedirs(bdir)
    n = 0
    for kind, size in SIZE.items():
        group = [s for s in strings if s["kind"] == kind]
        size = -(-len(group) // -(-len(group) // size))
        for i in range(0, len(group), size):
            n += 1
            with open(os.path.join(bdir, "%02d_%s.jsonl" % (n, kind.replace("+", ""))), "w", encoding="utf-8") as f:
                for s in group[i:i + size]:
                    f.write(json.dumps({k: s[k] for k in ("sid", "en", "esp", "fra", "where") if s[k] is not None},
                                       ensure_ascii=False) + "\n")
            print("%02d %s %d" % (n, kind, len(group[i:i + size])))


if __name__ == "__main__":
    main()
