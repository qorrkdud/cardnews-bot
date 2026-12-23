"""채널 체크: 공식몰·무신사·올리브영 판매 상태를 모아 지난번과 비교한다.

py check.py <products.json> <저장 폴더> [--oy "price=..,list=..,rating=..,reviews=..,soldout=0|1,shades=.."] [--date YYYY-MM-DD]
"""
import argparse, csv, datetime, json, os, re, sys, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
FIELDS = ["date", "channel", "price", "list_price", "soldout", "rating", "reviews", "shades", "note"]


def get(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Referer": referer} if referer else {})})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def first(pattern, text, cast=str):
    m = re.search(pattern, text)
    return cast(m.group(1)) if m else None


def official(cfg):
    row = {"channel": "공식몰", "note": ""}
    try:
        html = get(cfg["url"])
        row["price"] = first(r"product_price\s*=\s*'(\d+)'", html, int)
        row["soldout"] = 1 if first(r"is_soldout_icon\s*=\s*'([TF])'", html) == "T" else 0
    except Exception as e:  # 읽지 못한 칸은 비워 둔다
        row["note"] += f"상품 페이지 확인 못 함({e.__class__.__name__}) "
    c = cfg.get("crema")
    if c:
        try:
            j = json.loads(get(f"https://{c['host']}/api/{c['mall']}/product_score?widget_id={c['widget_id']}&product_code={c['product_code']}&fields=scores_map"))
            row["rating"] = j.get("average_score")
            row["reviews"] = sum(int(v) for v in (j.get("scores_map") or {}).values())
        except Exception as e:
            row["note"] += f"리뷰 확인 못 함({e.__class__.__name__}) "
    return row


def musinsa(cfg):
    row = {"channel": "무신사", "note": ""}
    try:
        html = get(f"https://www.musinsa.com/products/{cfg['goods_no']}", "https://www.musinsa.com/")
        row["price"] = first(r'"salePrice":(\d+)', html, int)
        row["list_price"] = first(r'"normalPrice":(\d+)', html, int)
        sale = first(r'"goodsSaleType":"([A-Z_]+)"', html)
        oos = first(r'"isOutOfStock":(true|false)', html)
        row["soldout"] = 1 if sale == "SOLDOUT" or oos == "true" else 0
        row["rating"] = first(r'"satisfactionScore":([0-9.]+)', html, float)
        row["reviews"] = first(r'"totalCount":(\d+)', html, int)
    except Exception as e:
        row["note"] += f"상품 페이지 확인 못 함({e.__class__.__name__}) "
    return row


def oliveyoung(arg):
    row = {"channel": "올리브영", "note": "브라우저로 읽음"}
    if not arg:
        row["note"] = "확인 못 함(브라우저 값 없음)"
        return row
    for part in arg.split(","):
        k, _, v = part.partition("=")
        k, v = k.strip(), v.strip()
        key = {"price": "price", "list": "list_price", "rating": "rating", "reviews": "reviews", "soldout": "soldout", "shades": "shades"}.get(k)
        if key and v:
            row[key] = float(v) if key == "rating" else int(v)
    return row


def load_prev(path, today):
    if not os.path.exists(path):
        return {}, None
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    dates = sorted({r["date"] for r in rows if r["date"] < today})
    if not dates:
        return {}, None
    last = dates[-1]
    return {r["channel"]: r for r in rows if r["date"] == last}, last


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def changes(now, prev):
    out = []
    for r in now:
        p = prev.get(r["channel"])
        if not p:
            continue
        ch = r["channel"]
        if str(r.get("soldout", "")) != str(p.get("soldout", "")) and r.get("soldout") is not None and p.get("soldout") not in ("", None):
            out.append(f"{ch}: {'재입고' if int(r['soldout']) == 0 else '품절'}")
        a, b = num(r.get("price")), num(p.get("price"))
        if a is not None and b is not None and a != b:
            out.append(f"{ch}: 판매가 {int(b):,}원 → {int(a):,}원")
        a, b = num(r.get("rating")), num(p.get("rating"))
        if a is not None and b is not None and b - a >= 0.1:
            out.append(f"{ch}: 평점 {b} → {a} (떨어짐, 리뷰 직접 읽기)")
        a, b = num(r.get("reviews")), num(p.get("reviews"))
        if a is not None and b is not None and a != b:
            out.append(f"{ch}: 리뷰 {int(b):,} → {int(a):,} (+{int(a - b):,})")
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--oy", default="")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    ch = cfg["channels"]
    rows = []
    if "공식몰" in ch:
        rows.append(official(ch["공식몰"]))
    if "무신사" in ch:
        rows.append(musinsa(ch["무신사"]))
    if "올리브영" in ch:
        rows.append(oliveyoung(a.oy))
    for r in rows:
        r["date"] = a.date

    os.makedirs(a.out, exist_ok=True)
    hist = os.path.join(a.out, "history.csv")
    prev, prev_date = load_prev(hist, a.date)
    old = [r for r in csv.DictReader(open(hist, encoding="utf-8-sig"))] if os.path.exists(hist) else []
    old = [r for r in old if r["date"] != a.date]
    with open(hist, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for r in old + rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})

    diff = changes(rows, prev)
    sold = [r for r in rows if r.get("soldout") == 1]
    lines = [f"# 채널 체크 · {cfg.get('product', '')} · {a.date}", "",
             "| 채널 | 상태 | 판매가 | 정가 | 평점 | 리뷰 수 | 메모 |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['channel']} | {cell(r.get('soldout'), 'sold')} | {cell(r.get('price'), 'won')} | {cell(r.get('list_price'), 'won')} | {cell(r.get('rating'))} | {cell(r.get('reviews'), 'int')} | {r.get('note', '').strip()} |")
    lines += ["", f"## 지난번({prev_date or '기록 없음'})과 달라진 것"]
    lines += [f"- {d}" for d in diff] or ["- 없음" if prev_date else "- 첫 기록이라 비교할 것이 없어요."]
    lines += ["", "## 사람이 정할 것"]
    if len(sold) == len(rows) and rows:
        lines.append("- 모든 채널이 품절이에요. 재입고 날짜가 나오기 전에는 시딩·광고를 멈출지 정해요.")
    elif sold:
        lines.append(f"- 품절 채널: {', '.join(r['channel'] for r in sold)}. 판매 중인 채널로 손님을 보낼지 정해요.")
    lines.append("- 숫자가 화면과 다르면 화면 값을 믿고 설정 파일을 고쳐요.")
    folder = os.path.join(a.out, f"{a.date}_채널체크_{cfg.get('product', '제품').replace(' ', '')}")
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, "result.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
