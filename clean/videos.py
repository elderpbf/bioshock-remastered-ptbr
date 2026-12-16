"""Cut the English director's-commentary subtitles (.srt) into translator batches.

    python -P clean/videos.py   ->  work/clean/videos.jsonl, work/clean/batches/1N_video.jsonl

Kept apart from batches.py so its batch numbers and sids (from 100000) never shift the text batches.
One string per subtitle block: {sid, en, where}; `where` is file and block number.
"""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WORK = os.path.join(ROOT, "work", "clean")
SRC = os.path.join(ROOT, "backup", "stock", "BinkMovies")
FIRST_SID, FIRST_BATCH, SIZE = 100000, 10, 450


def decode(data):
    return data[2:].decode("utf-16le") if data[:2] == b"\xff\xfe" else data.decode("utf-8-sig")


def main():
    out = []
    for p in sorted(glob.glob(os.path.join(SRC, "*_INT.srt"))):
        name = os.path.basename(p)
        for block in re.split(r"\r?\n\s*\r?\n", decode(open(p, "rb").read()).strip()):
            lines = block.splitlines()
            if len(lines) >= 3:
                out.append(dict(sid=FIRST_SID + len(out), en="\n".join(lines[2:]), where="%s %s" % (name, lines[0].strip()),
                                file=name, key=lines[0].strip()))
    with open(os.path.join(WORK, "videos.jsonl"), "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    n = -(-len(out) // SIZE)
    size = -(-len(out) // n)
    for b in range(n):
        path = os.path.join(WORK, "batches", "%02d_video.jsonl" % (FIRST_BATCH + b))
        with open(path, "w", encoding="utf-8") as f:
            for o in out[b * size:(b + 1) * size]:
                f.write(json.dumps({k: o[k] for k in ("sid", "en", "where")}, ensure_ascii=False) + "\n")
        print(os.path.basename(path), len(out[b * size:(b + 1) * size]))


if __name__ == "__main__":
    main()
