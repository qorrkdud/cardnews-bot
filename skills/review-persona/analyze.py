"""리뷰 csv를 고객 유형으로 나누고, 1~3점 리뷰의 불만을 센다.
쓰는 법: py analyze.py <리뷰.csv> <규칙.json> <저장 폴더> [--check <이전 불만분류.csv>]
csv 칸: 채널, 별점, 리뷰 (있으면 피부타입, 연령대(공식몰), 체험단)"""
import csv, json, re, sys, random, collections
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
src, rules_p, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
chk = sys.argv[sys.argv.index("--check")+1] if "--check" in sys.argv else None
R = json.load(open(rules_p, encoding="utf-8"))
rows = list(csv.DictReader(open(src, encoding="utf-8-sig", newline="")))
P = [(p["id"], p["name"], re.compile(p["text"]), re.compile(p["skin"]) if p.get("skin") else None) for p in R["personas"]]
NEG = re.compile(R.get("negation", "$^"))
class Rx:
    def __init__(s, c): s.rx = re.compile(c["re"]); s.neg = c.get("neg")
    def search(s, t):
        for m in s.rx.finditer(t):
            if not (s.neg and NEG.search(t[m.end():m.end()+8])): return True
        return False
C = [(c["name"], Rx(c)) for c in R["complaints"]]
def persona(r):
    t = r.get("리뷰", ""); sk = r.get("피부타입", "")
    for pid, _, tx, skr in P:
        if tx.search(t) or (skr and skr.search(sk)): return pid
    return ""
norm = lambda t: re.sub(r"\s+", "", t)[:60]
# 1. 정리
total = len(rows); by_ch = collections.Counter(r["채널"] for r in rows)
for r in rows: r["_p"] = persona(r)
base = [r for r in rows if r["채널"] not in R["rate_exclude_channels"]]
share = collections.Counter(r["_p"] for r in base)
# 2. 1~3점: 글 있음, 체험단 빼기, 같은 글 빼기
seen=set(); low=[]
for r in rows:
    if r["별점"] in ("1","2","3") and r.get("리뷰","").strip() and r.get("체험단","")!="Y":
        k=norm(r["리뷰"])
        if k in seen: continue
        seen.add(k); low.append(r)
UNLESS = {c["name"]: c.get("unless") for c in R["complaints"]}
for r in low:
    hit = [n for n, rx in C if rx.search(r["리뷰"])]
    r["_c"] = [n for n in hit if UNLESS.get(n) not in hit]
res = {"product": R["product"], "rows": total, "channels": dict(by_ch), "rate_base": len(base), "personas": [], "low_total": len(low)}
for pid, name, *_ in P:
    grp = [r for r in base if r["_p"]==pid]
    lw = [r for r in low if r["_p"]==pid and not r["채널"].startswith("쿠팡")]
    cc = collections.Counter(c for r in lw for c in r["_c"])
    ch = collections.Counter(r["채널"] for r in grp)
    quotes = {}
    for n,_ in C:
        cand = sorted({r["리뷰"].strip().replace("\n"," ") for r in lw if n in r["_c"] and 8 <= len(r["리뷰"].strip()) <= 40}, key=len)
        quotes[n] = cand[:3]
    res["personas"].append({"id": pid, "name": name, "count": len(grp), "share": round(100*len(grp)/len(base),1),
        "top_channel": [[c, round(100*v/len(grp))] for c,v in ch.most_common(2)],
        "low": len(lw), "complaints": [[c, round(100*v/len(lw),1)] for c,v in cc.most_common()], "quotes": quotes})
res["none_share"] = round(100*share[""]/len(base),1)
# 3. 표본: 불만마다 10개를 뽑아 사람이 읽는다
random.seed(7)
with open(out/"표본_확인용.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["불만","맞음(Y/N)","리뷰"])
    for n,_ in C:
        pool=[r for r in low if n in r["_c"]]
        for r in random.sample(pool, min(10,len(pool))): w.writerow([n,"",r["리뷰"].replace("\n"," ")])
# 4. 이전 결과와 비교
if chk:
    old = {norm(r["리뷰"]): r for r in csv.DictReader(open(chk, encoding="utf-8-sig"))}
    m = {"향·냄새":"향·냄새 불만","건조·당김":"건조·당김","자극·트러블":"피부 자극·트러블 악화","효과를 못 느낌":"효과 체감 없음(써본 뒤)","아직 안 써 봄":"아직 사용 전·초기라 판단 보류","너무 뽀득함":"너무 뽀득함·장벽 손상 느낌"}
    both=[(r,old[norm(r["리뷰"])]) for r in low if norm(r["리뷰"]) in old]
    res["check"]={"matched":len(both),"by":{}}
    for n,o in m.items():
        a=sum(1 for r,x in both if n in r["_c"] and x[o]=="Y"); me=sum(1 for r,x in both if n in r["_c"]); them=sum(1 for r,x in both if x[o]=="Y")
        res["check"]["by"][n]={"agent":me,"before":them,"both":a}
json.dump(res, open(out/"result.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
