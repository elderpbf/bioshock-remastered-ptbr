"""Check translated batches against the rules, and against leaks from the fan translation.

    python -P clean/validate.py [NN ...]   ->  work/clean/report/NN.json, summary on stdout

A translation is work/clean/pt/NN.jsonl, {sid, pt} per line, for batch work/clean/batches/NN_*.jsonl.
Errors (must be fixed): missing or extra sid, markup that differs from the source, empty text.
Warnings (a reviewer looks): "would you kindly" without "faria a gentileza", an English game term left
in, a subtitle much longer than the English, English Title Case in a menu string, text that still
reads as English, and a long string byte-identical to the fan translation (only this script opens the
fan bundle; no translator or reviewer ever sees it).
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WORK = os.path.join(ROOT, "work", "clean")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import lbf

TOKEN = re.compile(r"\\[nr]|%[sdi]|<[^>]*>|\b(?:Text|Speaker|FriendlyName|HintName)=", re.I)
ENGLISH_TERMS = re.compile(r"\b(Splicers?|ADAM|EVE|Big Dadd(?:y|ies)|Little Sisters?|Vita-Chamber|Plasmids?|Gene Tonics?)\b")
ENGLISH_WORDS = re.compile(r"\b(the|and|you|your|with|this|that|have|will|from|what)\b", re.I)
SEP = re.compile(r"\),\s*\(")
LEAK_MIN = 25
NO_BREAK = {828}  # the English line break is only layout; our shorter label must not force a third line


def body(v):
    m = re.search(r'Text="(.*?)"', v or "", re.S | re.I)
    return (m.group(1) if m else (v or "")).strip().strip('"')


def fan_values():
    out = {}
    path = os.path.join(ROOT, "backup", "fan-v1.2", "Localizedint.lbf")
    if not os.path.exists(path):  # a fork without the fan bundle skips the leak check
        return out
    for name, data in lbf.read(path):
        sec = None
        for line in lbf.decode(data).splitlines():
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                sec = s[1:-1].lower()
            elif "=" in s and sec and not s.startswith(";"):
                v = s.split("=", 1)[1].strip()
                parts = SEP.split(v[2:-2]) if v.startswith("((") and v.endswith("))") else [v]
                for p in parts:
                    b = body(p)
                    if len(b) >= LEAK_MIN:
                        out[b] = name
    return out


def check(src, pt, fan):
    err, warn = [], []
    en = src.get("en") or src.get("esp") or ""
    if not pt.strip() and en.strip():
        err.append("empty")
    if src.get("sid") not in NO_BREAK and sorted(t.lower() for t in TOKEN.findall(en)) != sorted(t.lower() for t in TOKEN.findall(pt)):
        err.append("markup differs")
    if en.count('"') != pt.count('"'):
        err.append("quote count differs")
    if src.get("en"):
        if "kindly" in en.lower() and "gentileza" not in pt.lower():
            warn.append("would you kindly without faria a gentileza")
        if ENGLISH_TERMS.search(body(pt)):
            warn.append("English game term left: " + ENGLISH_TERMS.search(body(pt)).group(0))
        if len(ENGLISH_WORDS.findall(body(pt))) >= 2:
            warn.append("reads as English")
        if ".srt" in src.get("where", "") and pt.count("\n") != en.count("\n"):
            warn.append("line breaks differ from the video subtitle")
        if ("Text=" in en or ".srt" in src.get("where", "")) and len(body(pt)) > 1.3 * len(body(en)) + 10:
            warn.append("subtitle %d%% of English" % (100 * len(body(pt)) // max(1, len(body(en)))))
        words = re.findall(r"[A-Za-zÀ-ÿ]+", body(pt))
        if 3 <= len(words) <= 8 and all(w[0].isupper() for w in words if len(w) > 3) and not body(pt).isupper():
            warn.append("Title Case")
    if body(pt) in fan:
        warn.append("identical to fan text (%s)" % fan[body(pt)])
    return err, warn


def main(which):
    fan = fan_values()
    os.makedirs(os.path.join(WORK, "report"), exist_ok=True)
    for bpath in sorted(glob.glob(os.path.join(WORK, "batches", "*.jsonl"))):
        nn = os.path.basename(bpath)[:2]
        ppath = os.path.join(WORK, "pt", nn + ".jsonl")
        if (which and nn not in which) or not os.path.exists(ppath):
            continue
        src = {o["sid"]: o for o in map(json.loads, open(bpath, encoding="utf-8"))}
        pts = {}
        for line in open(ppath, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                pts[o["sid"]] = o["pt"]
        rep = {"missing": sorted(set(src) - set(pts)), "extra": sorted(set(pts) - set(src)), "items": []}
        for sid, s in src.items():
            if sid in pts:
                e, w = check(s, pts[sid], fan)
                if e or w:
                    rep["items"].append(dict(sid=sid, errors=e, warnings=w, en=s.get("en") or s.get("esp"), pt=pts[sid]))
        json.dump(rep, open(os.path.join(WORK, "report", nn + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ne = sum(1 for i in rep["items"] if i["errors"])
        nw = sum(1 for i in rep["items"] if i["warnings"])
        print("%s: %d strings, missing %d, extra %d, errors %d, warnings %d" % (nn, len(src), len(rep["missing"]), len(rep["extra"]), ne, nw))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
