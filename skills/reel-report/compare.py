"""A안과 B안의 비율을 계산하고, 차이가 우연인지 거칠게 확인한다. 추가 설치 없음."""
import json, math, sys
sys.stdout.reconfigure(encoding="utf-8")
NAMES = {"hook3": "3초 재생률", "saves": "저장률", "shares": "공유율", "clicks": "클릭률"}

def share(v, key):
    """비율(0~1)과 해당 건수"""
    n, x = v.get("views"), v.get(key)
    if not n or x is None: return None
    r = x / 100 if key == "hook3" else x / n
    if not 0 <= r <= 1: raise SystemExit(f"[확인] {NAMES[key]} 숫자가 이상합니다: {x} (조회수 {n})")
    return r, r * n

def check(a, b, na, nb):
    """차이가 우연이 아닐 가능성이 큰지. 건수가 적으면 판단하지 않는다."""
    p = (a[1] + b[1]) / (na + nb)
    if min(na * p, nb * p, na * (1 - p), nb * (1 - p)) < 5: return "숫자가 적어 판단 못 함"
    z = abs(a[0] - b[0]) / math.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    return "차이 있음" if z >= 1.96 else "우연일 수 있음"

def main(path):
    d = json.load(open(path, encoding="utf-8-sig")); a, b = d["a"], d["b"]
    diff, unknown, seen, win = d.get("different") or [], d.get("unknown") or [], [], []
    if a.get("views") and b.get("views"):
        print(f"조회수: A안 {a['views']:,}회, B안 {b['views']:,}회 (퍼진 정도만 보여 줌)")
    for k, name in NAMES.items():
        x, y = share(a, k), share(b, k)
        if not x or not y: print(f"{name}: 숫자 없음"); continue
        r = check(x, y, a["views"], b["views"]); seen.append(k)
        print(f"{name}: A안 {x[0]:.1%}, B안 {y[0]:.1%} → {r}")
        if r == "차이 있음": win.append((name, "A안" if x[0] > y[0] else "B안"))
        elif r.startswith("숫자"): seen.pop()
    if diff: print("달랐던 조건:", ", ".join(diff))
    if unknown: print("모르는 조건:", ", ".join(unknown))
    if diff or unknown: end = "아직 모른다 (" + ("조건이 달랐음" if diff else "모르는 조건이 있음") + ("" if seen else ", 비교할 비율도 없음") + ")"
    elif not seen: end = "아직 모른다 (비교할 비율이 없거나 숫자가 적음)"
    elif not win: end = "차이를 말하기 어렵다 (우연일 수 있음)"
    elif len({w for _, w in win}) > 1: end = "갈렸다: " + ", ".join(f"{n}은 {w}" for n, w in win)
    else: end = f"{win[0][1]}이 나았다 ({', '.join(n for n, _ in win)})"
    print("결론:", end)

if __name__ == "__main__":
    if len(sys.argv) != 2: raise SystemExit("사용법: py compare.py <숫자.json>")
    main(sys.argv[1])
