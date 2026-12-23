"""신제품 아이디어 찾기: 리뷰에서 '손님이 이미 하는 것·좋아하는 것·아쉬운 것'을 세고, 확인용으로 10개씩 뽑는다.
쓰는 법: py -I find.py <리뷰.json> <규칙.json> <결과폴더>
리뷰.json: [{"채널":..,"날짜":..,"별점":..,"리뷰":..}, ...]
"""
import sys, json, re, csv, random, os
sys.stdout.reconfigure(encoding='utf-8')
src, rules_p, out = sys.argv[1:4]
reviews = json.load(open(src, encoding='utf-8'))
rules = json.load(open(rules_p, encoding='utf-8'))
ch = rules.get('channel')
rv = [r for r in reviews if not ch or r.get('채널') == ch]
os.makedirs(out, exist_ok=True)
rows, lines = [], [f"# 신제품 아이디어 찾기 · {rules['product']}", f"리뷰 {len(rv):,}개 ({ch or '전체'})", "",
                   "| 구분 | 신호 | 리뷰 수 | 비율 | 기획 후보 |", "|---|---|---|---|---|"]
rnd = random.Random(7)
for s in rules['signals']:
    hit = [r for r in rv if re.search(s['pattern'], r['리뷰'])]
    lines.append(f"| {s['kind']} | {s['name']} | {len(hit):,} | {len(hit)/len(rv)*100:.1f}% | {s['idea']} |")
    for r in rnd.sample(hit, min(10, len(hit))):
        rows.append([s['name'], r.get('날짜',''), r.get('별점',''), re.sub(r'\s+',' ',r['리뷰'])[:200], ''])
lines += ["", "확인: 신호마다 10개를 사람이 읽고 '확인용_읽기.csv'의 맞음 칸에 O/X를 적는다. 10개 중 7개 미만이면 규칙을 고친다."]
open(os.path.join(out,'결과.md'),'w',encoding='utf-8').write('\n'.join(lines))
with open(os.path.join(out,'확인용_읽기.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w = csv.writer(f); w.writerow(['신호','날짜','별점','리뷰','맞음(O/X)']); w.writerows(rows)
print('\n'.join(lines))
