"""Parse raw page texts (data/raw/<date>.jsonl) into metrics, then write data/data.js for the dashboard.

usage: python -X utf8 collect/build.py [YYYY-MM-DD]   (no date = rebuild data.js only)
"""
import csv, json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MET = DATA / "metrics.csv"      # date,work,platform,metric,value,source
EPS = DATA / "episodes.csv"     # date,work,platform,ep,views

def num(s):
    return int(s.replace(",", "")) if s is not None else None

def grab(pat, text, flags=0):
    m = re.search(pat, text, flags)
    return num(m.group(1)) if m else None

def parse(key, text):
    """Return (metrics dict, episodes list[(ep, views)]) for one page."""
    w, plat = key.split(".")
    m, eps = {}, []
    if plat == "munpia":
        h = re.search(r"\n글\n[^\n]+\n([\d,]+)\n([\d,]+)\n([\d,]+)\n", "\n" + text)
        if h:
            m["views"], m["favorites"], m["recs"] = map(num, h.groups())
        m["comments"] = grab(r"댓글([\d,]+)", text)
        m["episodes"] = grab(r"연재글([\d,]+)", text)
        for g in re.finditer(r"\n(\d+)\n무료\n[^\n]+\n(?:\+\d+\n)?수정\n[^\n]+\n([\d,]+)\n", text):  # "+N" = comment badge
            eps.append((int(g.group(1)), num(g.group(2))))
    elif plat == "joara":
        h = re.search(r"니그스\n([\d,]+)\n([\d,]+)\n([\d,]+)\n([\d,]+)", text)
        if h:
            m["views"], m["recs"], m["favorites"], m["comments"] = map(num, h.groups())
    elif plat == "naver":
        m["interest"] = grab(r"관심 ([\d,]+)", text)
        m["episodes"] = grab(r"작품 회차\(([\d,]+)\)", text)
    elif plat == "novelpia":
        m["views"] = grab(r"조회([\d,]+)", text)
        m["recs"] = grab(r"추천([\d,]+)", text)
        m["favorites"] = grab(r"선호([\d,]+)", text)
        m["alarms"] = grab(r"알람([\d,]+)", text)
        m["episodes"] = grab(r"회차([\d,]+)회차", text)
        for g in re.finditer(r"EP\.(\d+)\s+[\d,]+\s+([\d,]+)\s+[\d,]+", text):
            eps.append((int(g.group(1)), num(g.group(2))))
    elif plat == "rr":
        m["views"] = grab(r"TOTAL VIEWS :\s*([\d,]+)", text)
        m["followers"] = grab(r"FOLLOWERS :\s*([\d,]+)", text)
        m["favorites"] = grab(r"FAVORITES :\s*([\d,]+)", text)
        m["ratings"] = grab(r"RATINGS :\s*([\d,]+)", text)
        m["episodes"] = grab(r"([\d,]+) Chapters", text)
    elif plat == "wattpad":
        m["views"] = grab(r"Reads ([\d,]+)", text)
        m["votes"] = grab(r"Votes ([\d,]+)", text)
        m["episodes"] = grab(r"Parts ([\d,]+)", text)
    elif plat == "kakuyomu":
        h = re.search(r"★\n([\d,]+)\n([\d,]+)\n小説のフォロワー", text)
        if h:
            m["stars"], m["followers"] = map(num, h.groups())
    elif plat == "narou":
        m["bookmarks"] = grab(r"ブックマーク登録\n([\d,]+)件", text)
        m["total_pt"] = grab(r"総合評価\n([\d,]+)pt", text)
        m["rating_pt"] = grab(r"評価ポイント\n([\d,]+)pt", text)
        m["comments"] = grab(r"感想\n([\d,]+)件", text)
        m["reviews"] = grab(r"レビュー\n([\d,]+)件", text)
        m["episodes"] = grab(r"全([\d,]+)エピソード", text)
    elif plat == "kasasagi":
        m["views"] = grab(r"累計ページビュー\n([\d,]+)PV", text)
        m["uniques"] = grab(r"累計ユニークアクセス\n([\d,]+)人", text)
        m["pv_yesterday"] = grab(r"昨日[^\n]*\n合計([\d,]+)PV", text)
        m["pv_7d"] = grab(r"直近7日間[^\n]*\n合計([\d,]+)PV", text)
    elif plat == "narou_imp":
        if "感想が書かれていません" in text:
            m["comment_list_empty"] = 1
    elif plat == "alpha":
        m["pt_24h"] = grab(r"24h\.ポイント\s+([\d,]+) pt", text)
        m["rank_24h"] = grab(r"24h\.ポイント\s+[\d,]+ pt \(([\d,]+)位", text)
        m["pt_week"] = grab(r"週間ポイント\s+([\d,]+) pt", text)
        m["pt_total"] = grab(r"累計ポイント\s+([\d,]+) pt", text)
    elif plat == "estar":
        h = re.search(r"更新日[^\n]*\n\s*\n?\s*([\d,]+)\s+([\d,]+)", text)
        if h:
            m["stars"], m["shelf"] = map(num, h.groups())
        m["comments"] = grab(r"感想・レビュー\n([\d,]+)件", text)
        m["episodes"] = grab(r"全([\d,]+)エピソード", text)
    return {k: v for k, v in m.items() if v is not None}, eps

def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)

def ingest(date):
    raw = DATA / "raw" / f"{date}.jsonl"
    mrows, erows, problems = [], [], []
    for line in raw.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("error"):
            problems.append(f"{d['key']}: {d['error'][:80]}")
            continue
        m, eps = parse(d["key"].replace("munpia_old", "munpia"), d.get("text", ""))
        w, plat = d["key"].split(".")
        if plat == "munpia_old":    # same list sorted oldest-first: the author page shows only 30 rows, so this keeps ep 1~30
            plat, m = "munpia", {}
            if not eps:
                problems.append(f"{d['key']}: no episodes parsed")
        if plat == "kasasagi":
            plat = "narou"          # kasasagi is narou's own access log
        if plat == "narou_imp":
            continue
        if d["key"] in ("w1.wattpad", "w1.estar"):
            m.pop("episodes", None)  # these counts include old drafts / unpublished slots, not published episodes
        if not m and not d["key"].endswith(".munpia_old"):
            problems.append(f"{d['key']}: no metrics parsed")
        for k, v in m.items():
            mrows.append({"date": date, "work": w, "platform": plat, "metric": k, "value": v, "source": "auto"})
        for ep, v in eps:
            if any(r["work"] == w and r["platform"] == plat and r["ep"] == ep for r in erows):
                continue
            erows.append({"date": date, "work": w, "platform": plat, "ep": ep, "views": v})
    old = [r for r in read_csv(MET) if not (r["date"] == date and r["source"] == "auto")]
    write_csv(MET, old + mrows, ["date", "work", "platform", "metric", "value", "source"])
    # A rerun the same day replaces only the work/platform pairs it actually read: a page whose episode list
    # did not load (12/30 evening: w1.novelpia text without the list) keeps that day's earlier rows.
    got = {(r["work"], r["platform"]) for r in erows}
    olde = [r for r in read_csv(EPS) if r["date"] != date or (r["work"], r["platform"]) not in got]
    kept = sum(r["date"] == date for r in olde)
    if kept:
        problems.append(f"kept {kept} earlier episode rows of {date} (no list read this run)")
    write_csv(EPS, olde + erows, ["date", "work", "platform", "ep", "views"])
    print(f"{date}: {len(mrows)} metrics, {len(erows)} episode rows" + (f"; problems: {problems}" if problems else ""))

def load_json(name, default):
    p = DATA / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default

def build_js():
    metrics = [[r["date"], r["work"], r["platform"], r["metric"], int(r["value"])] for r in read_csv(MET)]
    eps = read_csv(EPS)
    last = max((r["date"] for r in eps), default=None)
    # per work/platform, use its latest date (a page that failed today keeps yesterday's funnel)
    latest = {}
    for r in eps:
        k = (r["work"], r["platform"])
        latest[k] = max(latest.get(k, ""), r["date"])
    episodes = [[r["work"], r["platform"], int(r["ep"]), int(r["views"])] for r in eps if r["date"] == latest[(r["work"], r["platform"])]]
    out = {
        "generated": max((m[0] for m in metrics), default=""),
        "works": load_json("works.json", []),
        "metrics": metrics,
        "episodes": {"date": last, "rows": episodes},
        "notes": load_json("notes.json", {}),
        "feedback": load_json("feedback.json", []),
    }
    (DATA / "data.js").write_text("window.DASH = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"data.js: {len(metrics)} metric rows, {len(episodes)} episode rows (episodes as of {last})")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        ingest(sys.argv[1])
    build_js()
