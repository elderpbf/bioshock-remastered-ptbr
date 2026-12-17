"""Fold the completed poster and sign captions into the translation.

    python -P clean/signs_merge.py   reads work/clean/signs/out_*.jsonl, rewrites work/clean/pt/NN.jsonl

The game's captions are 2K's short labels; work/clean/signs/brief.md had agents complete them from the
English BioShock Wiki. Only captions with a source URL replace the current text; "kept" ones are skipped.
"""
import glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work", "clean")


def main():
    new = {}
    for p in glob.glob(os.path.join(WORK, "signs", "out_*.jsonl")):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                if o["source"] != "kept":
                    new[o["sid"]] = o["pt"]
    changed = 0
    for p in sorted(glob.glob(os.path.join(WORK, "pt", "*.jsonl"))):
        raw = open(p, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        out = []
        for line in raw.splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            if o["sid"] in new and o["pt"] != new[o["sid"]]:
                o["pt"] = new.pop(o["sid"])
                changed += 1
            out.append(json.dumps(o, ensure_ascii=False))
        open(p, "w", encoding="utf-8", newline="").write(nl.join(out) + nl)
    print("captions completed:", changed)


if __name__ == "__main__":
    main()
