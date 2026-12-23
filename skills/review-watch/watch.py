"""리뷰 불만 감시: 정해 둔 불만의 비율을 세고 목표와 비교한다.

py watch.py <products.json> <rules.json> <저장 폴더> [--days 14 | --since YYYY-MM-DD | --all] [--csv 추가.csv] [--confirm 확인용.csv] [--reuse]

규칙 파일의 title·folder·action_over·action_ok로 같은 틀을 다른 감시(예: 품질 불만)에 쓴다.
"""
import argparse, csv, datetime, html as H, json, os, re, sys, time, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"


def get_json(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Referer": referer} if referer else {})})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def musinsa(goods_no, since):
    out, page = [], 0
    while True:
        u = (f"https://goods.musinsa.com/api2/review/v1/view/list?page={page}&pageSize=20&goodsNo={goods_no}"
             f"&sort=new&selectedSimilarNo={goods_no}&myFilter=false&hasPhoto=false&isExperience=false")
        lst = (get_json(u, "https://www.musinsa.com/").get("data") or {}).get("list") or []
        if not lst:
            break
        stop = False
        for v in lst:
            d = (v.get("createDate") or "")[:10]
            if since and d < since:
                stop = True
                break
            out.append({"채널": "무신사", "날짜": d, "별점": v.get("grade"), "리뷰": v.get("content") or ""})
        if stop:
            break
        page += 1
        time.sleep(0.2)
    return out


def crema(c, since):
    out, page = [], 1
    while True:
        u = (f"https://{c['host']}/api/{c['mall']}/reviews?product_code={c['product_code']}"
             f"&widget_id={c['widget_id']}&widget_style=list_v3&per=100&page={page}")
        lst = get_json(u).get("reviews") or []
        if not lst:
            break
        stop = False
        for v in lst:
            d = (v.get("created_at") or "")[:10]
            if since and d < since:
                stop = True
                break
            text = H.unescape(re.sub(r"<[^>]+>", " ", v.get("filtered_message") or ""))
            out.append({"채널": "공식몰", "날짜": d, "별점": v.get("score"), "리뷰": text})
        if stop:
            break
        page += 1
        time.sleep(0.2)
    return out


def find(text, rules):
    """리뷰 하나에서 불만 후보를 찾는다. [(종류, 원인, 낱말)]"""
    t = re.sub(r"\s+", " ", text)
    before, after = rules.get("neg_before", []), rules.get("neg_after", [])
    compare = rules.get("compare_before", [])
    hits = []
    for kind, causes in rules["kinds"].items():
        for cause, words in causes.items():
            for w in words:
                for m in re.finditer(re.escape(w), t):
                    pre = t[max(0, m.start() - 5):m.start()]
                    post = t[m.end():m.end() + 10]
                    if any(b in pre for b in before) or any(a in post for a in after):
                        continue  # "안 무거워요", "들뜨지 않아요" 같은 칭찬
                    if any(c in t[max(0, m.start() - 30):m.start()] for c in compare):
                        continue  # "쿠션은 답답한데 이건" 같은 다른 제품 이야기
                    hits.append((kind, cause, w))
                    break
    seen, out = set(), []
    for h in hits:
        if (h[0], h[1]) not in seen:
            seen.add((h[0], h[1]))
            out.append(h)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("rules"); ap.add_argument("out")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--days", type=int, default=14)
    g.add_argument("--since")
    g.add_argument("--all", action="store_true")
    ap.add_argument("--csv")
    ap.add_argument("--confirm")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--reuse", action="store_true", help="같은 날 모은 리뷰(reviews.json)를 다시 쓴다")
    a = ap.parse_args()

    cfg = json.load(open(a.config, encoding="utf-8"))
    rules = json.load(open(a.rules, encoding="utf-8"))
    since = None if a.all else (a.since or (datetime.date.fromisoformat(a.date) - datetime.timedelta(days=a.days)).isoformat())
    ch = cfg["channels"]
    reviews, notes = [], []
    name = cfg.get("product", "제품")
    title = rules.get("title", "리뷰 불만 감시")
    folder = os.path.join(a.out, f"{a.date}_{rules.get('folder', '리뷰감시')}_{name.replace(' ', '')}")
    os.makedirs(folder, exist_ok=True)
    raw = os.path.join(a.out, f"{a.date}_리뷰원본_{name.replace(' ', '')}.json")
    if a.reuse and os.path.exists(raw):
        reviews = json.load(open(raw, encoding="utf-8"))
        ch = {}
    if "무신사" in ch:
        try:
            reviews += musinsa(ch["무신사"]["goods_no"], since)
        except Exception as e:
            notes.append(f"무신사 확인 못 함({e.__class__.__name__})")
    if "공식몰" in ch and ch["공식몰"].get("crema"):
        try:
            reviews += crema(ch["공식몰"]["crema"], since)
        except Exception as e:
            notes.append(f"공식몰 확인 못 함({e.__class__.__name__})")
    if not a.reuse or not os.path.exists(raw):
        json.dump(reviews, open(raw, "w", encoding="utf-8"), ensure_ascii=False)  # 채널·날짜·별점·글만, 작성자 이름은 없음
    if a.csv:
        for r in csv.DictReader(open(a.csv, encoding="utf-8-sig")):
            if not since or r.get("날짜", "") >= since:
                reviews.append({k: r.get(k, "") for k in ("채널", "날짜", "별점", "리뷰")})

    seen_txt, uniq = set(), []
    for r in reviews:  # 같은 글이 여러 번 잡히면 하나만 센다
        key = (r["채널"], r["날짜"], str(r["별점"]), re.sub(r"\s+", "", r["리뷰"]))
        if key in seen_txt:
            continue
        seen_txt.add(key)
        uniq.append(r)
    dup = len(reviews) - len(uniq)
    reviews = uniq
    if dup:
        notes.append(f"같은 글 {dup}개 뺌")

    cand = []
    for i, r in enumerate(reviews):
        for kind, cause, w in find(r["리뷰"], rules):
            cand.append({"id": i, "채널": r["채널"], "날짜": r["날짜"], "별점": r["별점"], "종류": kind,
                         "원인": cause, "낱말": w, "리뷰": r["리뷰"].replace("\n", " ")[:300], "맞음": ""})

    confirmed = None
    if a.confirm:
        ok = {(row["id"], row["원인"]) for row in csv.DictReader(open(a.confirm, encoding="utf-8-sig"))
              if row.get("맞음", "").strip().upper() == "Y"}
        confirmed = [c for c in cand if (str(c["id"]), c["원인"]) in ok]

    use = confirmed if confirmed is not None else cand
    label = "확정" if confirmed is not None else "후보"
    total = len(reviews)
    bad_ids = {c["id"] for c in use}
    rate = len(bad_ids) / total if total else 0
    limit = rules.get("limit", 0.03)
    small = rules.get("small_n", 50)
    by_cause = {}
    for c in use:
        by_cause.setdefault((c["종류"], c["원인"]), set()).add(c["id"])
    if total < small:
        over = any(len(v) >= rules.get("small_repeat", 3) for v in by_cause.values())
        rule_txt = f"리뷰가 {small}개 미만이라 같은 원인 {rules.get('small_repeat', 3)}개부터 조치"
    else:
        over = rate > limit
        rule_txt = f"목표 {limit:.0%} 이하"

    per = {}
    for r in reviews:
        per[r["채널"]] = per.get(r["채널"], 0) + 1
    L = [f"# {title} · {name} · {a.date}", "",
         f"- 기간: {since or '전체'} ~ {a.date}",
         f"- 리뷰: " + " · ".join(f"{k} {v:,}개" for k, v in per.items()) + f" (합계 {total:,}개)",
         f"- 불만({', '.join(rules['kinds'])}) {label}: {len(bad_ids):,}개 = {rate:.1%} · {rule_txt}",
         f"- 판단: {'조치 필요' if over else '목표 안'}" + ("" if confirmed is not None else " (사람이 읽기 전 후보 기준)"), ""]
    if notes:
        L += [f"- 메모: {'; '.join(notes)}", ""]
    L += ["## 원인별", "", "| 종류 | 원인 | 리뷰 수 |", "|---|---|---|"]
    for (k, c), ids in sorted(by_cause.items(), key=lambda x: -len(x[1])):
        L.append(f"| {k} | {c} | {len(ids)} |")
    L += ["", "## 사람이 확인할 것"]
    if confirmed is None:
        L.append("- `확인용.csv`의 후보를 읽고 맞음 칸에 Y/N을 적은 뒤 `--confirm`으로 다시 돌린다.")
    if over:
        L.append("- " + rules.get("action_over", "원인별로 나눠 사용 가이드부터 고치고, 2주 뒤 다시 본다. 그래도 넘으면 다음 생산 때 제형을 고친다."))
    else:
        L.append("- " + rules.get("action_ok", "다음 확인: 출시 1~4주는 매주, 그 뒤는 2주마다."))
    open(os.path.join(folder, "result.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    if confirmed is None:
        with open(os.path.join(folder, "확인용.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, ["id", "채널", "날짜", "별점", "종류", "원인", "낱말", "리뷰", "맞음"])
            w.writeheader(); w.writerows(cand)
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
