"""성분에디터 채널 체크: 다이소몰·올리브영·공식몰 판매 상태를 모아 지난번과 비교하고,
지난번 이후 들어온 다이소몰 리뷰에서 손님 3유형 후보를 골라 둔다.

py check.py <products.json> <저장 폴더>
    --oy "price=28000,list=,rating=4.7,reviews=1404,soldout=0"     (올리브영 화면에서 읽은 값)
    --official "rating=4.8,reviews=653"                            (공식몰 리뷰 위젯에서 읽은 값)
    [--date YYYY-MM-DD] [--max-pages 10]
"""
import argparse, csv, datetime, json, os, re, sys, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
FIELDS = ["date", "channel", "price", "list_price", "soldout", "stock", "rating", "reviews", "note"]
DAISO_API = "https://fapi.daisomall.co.kr"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def post(path, body):
    req = urllib.request.Request(DAISO_API + path, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"User-Agent": UA, "Content-Type": "application/json",
                                          "Origin": "https://www.daisomall.co.kr", "Referer": "https://www.daisomall.co.kr/"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def first(pattern, text, cast=str):
    m = re.search(pattern, text)
    return cast(m.group(1)) if m else None


def from_arg(row, arg):
    for part in (arg or "").split(","):
        k, _, v = part.partition("=")
        k, v = k.strip(), v.strip()
        key = {"price": "price", "list": "list_price", "rating": "rating", "reviews": "reviews", "soldout": "soldout"}.get(k)
        if key and v:
            row[key] = float(v) if key == "rating" else int(v.replace(",", ""))
    return row


def daiso(cfg):
    row = {"channel": "다이소몰", "note": ""}
    try:
        d = post("/pd/pdr/pdDtl/selPdDtlInfo", {"pdNo": cfg["pd_no"]})["data"]
        row["price"] = d.get("pdPrc")
        row["rating"] = d.get("revwAvg")
        row["reviews"] = d.get("revwCnt")
        row["stock"] = d.get("stckQy")
        if row["stock"] is not None:
            row["soldout"] = 1 if int(row["stock"]) <= 0 else 0
        row["note"] = "재고는 온라인 기준(매장 재고와 다름)"
    except Exception as e:  # 읽지 못한 칸은 비워 둔다
        row["note"] = f"확인 못 함({e.__class__.__name__})"
    return row


def daiso_reviews(cfg, last_id, since, max_pages):
    """최신순으로 읽다가 지난번에 본 리뷰(last_id)나 since 날짜보다 오래된 리뷰가 나오면 멈춘다."""
    out, stop = [], False
    for page in range(1, max_pages + 1):
        body = {"pdNo": cfg["pd_no"], "pageSize": 20, "currentPage": page, "filter": "ALL", "sortCond": "LAT",
                "useCommonPaging": False, "cttsOnlyYn": "N", "onldPdNoList": []}
        lst = post("/pd/pds/revw/selRevwList", body)["data"].get("pdRevwList") or []
        if not lst:
            break
        for r in lst:
            rid = int(r.get("revwMngNo") or 0)
            day = (r.get("revwRgDtm") or "")[:10]
            if (last_id and rid <= last_id) or (not last_id and day < since):
                stop = True
                break
            text = re.sub(r"\s+", " ", (r.get("revwCn") or "")).strip()
            if text:
                out.append({"id": rid, "date": day, "star": r.get("stscVal"), "reorder": r.get("reOrdYn"), "text": text})
        if stop:
            break
    return out


def official(cfg, arg):
    row = {"channel": "공식몰", "note": ""}
    try:
        html = get(cfg["url"])
        row["price"] = first(r"product_price\s*=\s*'(\d+)'", html, int)
        row["soldout"] = 1 if first(r"is_soldout_icon\s*=\s*'([TF])'", html) == "T" else 0
    except Exception as e:
        row["note"] += f"상품 페이지 확인 못 함({e.__class__.__name__}) "
    if arg:
        from_arg(row, arg)
        row["note"] += "평점·리뷰는 브라우저로 읽음"
    else:
        row["note"] += "평점·리뷰 확인 못 함(브라우저 값 없음)"
    return row


def oliveyoung(arg):
    row = {"channel": "올리브영", "note": "브라우저로 읽음"}
    if not arg:
        row["note"] = "확인 못 함(브라우저 값 없음)"
        return row
    return from_arg(row, arg)


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_prev(path, today):
    if not os.path.exists(path):
        return {}, None, []
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    dates = sorted({r["date"] for r in rows if r["date"] < today})
    keep = [r for r in rows if r["date"] != today]
    if not dates:
        return {}, None, keep
    return {r["channel"]: r for r in rows if r["date"] == dates[-1]}, dates[-1], keep


def changes(now, prev):
    out = []
    for r in now:
        p = prev.get(r["channel"])
        if not p:
            continue
        ch = r["channel"]
        if r.get("soldout") is not None and p.get("soldout") not in ("", None) and int(r["soldout"]) != int(float(p["soldout"])):
            out.append(f"{ch}: {'재입고' if int(r['soldout']) == 0 else '품절'}")
        a, b = num(r.get("price")), num(p.get("price"))
        if a is not None and b is not None and a != b:
            out.append(f"{ch}: 판매가 {int(b):,}원 → {int(a):,}원")
        a, b = num(r.get("rating")), num(p.get("rating"))
        if a is not None and b is not None and b - a >= 0.1:
            out.append(f"{ch}: 평점 {b} → {a} (떨어짐 · 낮은 별점 리뷰를 직접 읽기)")
        a, b = num(r.get("reviews")), num(p.get("reviews"))
        if a is not None and b is not None and a != b:
            out.append(f"{ch}: 리뷰 {int(b):,} → {int(a):,} ({int(a - b):+,})")
        a, b = num(r.get("stock")), num(p.get("stock"))
        if a is not None and b is not None and a != b:
            out.append(f"{ch}: 온라인 재고 {int(b):,} → {int(a):,}")
    return out


def cell(v, kind=""):
    if v in (None, ""):
        return "확인 못 함"
    if kind == "won":
        return f"{int(float(v)):,}원"
    if kind == "sold":
        return "품절" if int(float(v)) else "판매 중"
    if kind == "int":
        return f"{int(float(v)):,}"
    return str(v)


def tag(reviews, persona):
    rules = {k: re.compile(v) for k, v in persona["rules"].items()}
    link = re.compile(persona.get("olive_link", "올리브영"))
    for r in reviews:
        r["flags"] = [k for k, rx in rules.items() if rx.search(r["text"])]
        r["olive"] = bool(link.search(r["text"]))
    return reviews


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--oy", default="")
    ap.add_argument("--official", default="")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--max-pages", type=int, default=10)
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    ch = cfg["channels"]
    os.makedirs(a.out, exist_ok=True)

    rows = [daiso(ch["다이소몰"]), oliveyoung(a.oy), official(ch["공식몰"], a.official)]
    for r in rows:
        r["date"] = a.date

    hist = os.path.join(a.out, "history.csv")
    prev, prev_date, keep = load_prev(hist, a.date)
    with open(hist, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for r in keep + rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})

    # 새 다이소 리뷰 → 손님 3유형 후보
    state_path = os.path.join(a.out, "state.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    last_id = state.get("daiso_last_review_id")
    since = (datetime.date.fromisoformat(a.date) - datetime.timedelta(days=7)).isoformat()
    try:
        new = tag(daiso_reviews(ch["다이소몰"], last_id, since, a.max_pages), cfg["persona"])
        rev_note = ""
    except Exception as e:
        new, rev_note = [], f"새 리뷰 확인 못 함({e.__class__.__name__})"

    folder = os.path.join(a.out, f"{a.date}_채널체크_성분에디터")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "새리뷰_다이소.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["날짜", "별점", "재구매", "유형 후보(자동)", "올영·공식몰 언급", "사람 확인(맞음/아님)", "본문"])
        for r in new:
            w.writerow([r["date"], r["star"], "Y" if r["reorder"] == "Y" else "", " · ".join(r["flags"]), "Y" if r["olive"] else "", "", r["text"]])
    if new and not rev_note:
        state["daiso_last_review_id"] = max(r["id"] for r in new)
        state["updated"] = a.date
        json.dump(state, open(state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    diff = changes(rows, prev)
    names = {k: v.get("name", "") for k, v in ch.items()}
    lines = [f"# 성분에디터 채널 체크 · {a.date}", "",
             "| 채널 | 제품 | 상태 | 판매가 | 평점 | 리뷰 수 | 온라인 재고 | 메모 |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['channel']} | {names.get(r['channel'], '')} | {cell(r.get('soldout'), 'sold')} | {cell(r.get('price'), 'won')} | "
                     f"{cell(r.get('rating'))} | {cell(r.get('reviews'), 'int')} | {cell(r.get('stock'), 'int') if r.get('stock') is not None else '-'} | {r.get('note', '').strip()} |")
    lines += ["", f"## 지난번({prev_date or '기록 없음'})과 달라진 것"]
    lines += [f"- {d}" for d in diff] or ["- 없음" if prev_date else "- 첫 기록이라 비교할 것이 없어요."]

    span = f"지난번 이후" if last_id else f"최근 7일({since}~)"
    lines += ["", f"## 새 다이소 리뷰 · {span} {len(new)}개 {rev_note}".rstrip()]
    if new:
        n = len(new)
        for k in cfg["persona"]["rules"]:
            c = sum(1 for r in new if k in r["flags"])
            lines.append(f"- {k}: 후보 {c}/{n}")
        lines.append(f"- 올리브영·공식몰을 말한 리뷰: {sum(1 for r in new if r['olive'])}/{n}")
        lines.append("- 후보는 단어로만 고른 것이에요. `새리뷰_다이소.csv`에서 유형마다 직접 읽고 '사람 확인' 칸을 채운 뒤 숫자를 확정해요.")
    lines.append(f"- 기준값: {cfg['persona']['baseline']}")

    lines += ["", "## 사람이 정할 것"]
    d = rows[0]
    if d.get("soldout") == 1:
        lines.append("- 다이소몰이 품절이에요. 1단 다이소 시딩 업로드를 미루거나, 올리브영 2단 쪽으로 링크를 돌릴지 정해요.")
    elif d.get("stock") is not None and int(d["stock"]) < ch["다이소몰"].get("low_stock", 50):
        lines.append(f"- 다이소몰 온라인 재고가 {int(d['stock'])}개로 적어요. 이번 주 1단 업로드 날짜를 재고와 맞출지 정해요.")
    if rows[1].get("soldout") == 1:
        lines.append("- 올리브영이 품절이에요. 2단 시딩과 광고를 멈출지 정해요.")
    sold = [r["channel"] for r in rows if r.get("soldout") == 1]
    if len(sold) == len(rows):
        lines.append("- 세 채널 모두 품절이에요. 재입고 날짜가 나오기 전 시딩·광고를 멈출지 정해요.")
    if not sold:
        lines.append("- 세 채널 모두 판매 중이에요. 시딩·광고 링크는 그대로 둬도 돼요.")
    lines.append("- 숫자가 화면과 다르면 화면 값을 믿고 설정 파일을 고쳐요.")

    open(os.path.join(folder, "result.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n저장: {folder}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
