# -*- coding: utf-8 -*-
"""제품 사진(흰 배경)에 돋보기를 대고 성분표를 확대한 모습을 만듭니다. (카드 안에 넣는 912x540 그림, 2배 크기로 저장)

실행: py templates/magnifier/make_magnifier.py 제품사진.jpg 글자.json 저장할이름.png
글자.json: 줄마다 [글자, 표시] 목록. 표시: "" 보통 / "mark" 형광펜 / "key" 진한 표시
성분 이름은 공식 전성분 그대로, 적힌 순서대로 씁니다. 중간을 줄였으면 … 를 넣습니다.
"""
import html, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import cv2
import numpy as np

EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def cutout(src, dst):
    """흰 배경을 지웁니다. 가장자리에서 이어진 흰색만 지워서 흰 라벨은 남깁니다."""
    im = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
    m = np.zeros((im.shape[0] + 2, im.shape[1] + 2), np.uint8)
    cv2.floodFill(im.copy(), m, (0, 0), 0, (3,) * 3, (3,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
    a = 255 - m[1:-1, 1:-1]
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    ys, xs = np.where(a > 128)
    out = np.dstack([im, a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imencode(".png", out)[1].tofile(dst)


def main():
    photo, words, out = sys.argv[1:4]
    tmp = Path(tempfile.mkdtemp(prefix="magnifier_"))
    cutout(photo, str(tmp / "p.png"))
    st = {"key": "background:#C9735A;color:#fff;font-weight:700", "mark": "background:#F8D3C0;font-weight:700"}
    lines = "".join("<div>" + "".join((f'<span style="{st[k]}">{html.escape(w)}</span>' if k else html.escape(w)) for w, k in ln) + "</div>"
                    for ln in json.loads(Path(words).read_text(encoding="utf-8")))
    (tmp / "i.html").write_text(f'''<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@500;700&display=swap">
<style>*{{box-sizing:border-box;margin:0}}body{{width:912px;height:540px;overflow:hidden;position:relative;font-family:"Noto Sans KR";color:#3B2A24;
background:linear-gradient(180deg,#FBE6DA 0 82%,#F5CDB8 82%)}}
.b{{position:absolute;left:-150px;top:60px;width:520px;height:520px;border-radius:50%;background:#FFEAA9}}
.sh{{position:absolute;left:92px;bottom:16px;width:245px;height:34px;border-radius:50%;background:#3B2A2455;filter:blur(12px)}}
.p{{position:absolute;left:96px;top:24px;height:486px}}
.h{{position:absolute;left:738px;top:408px;width:200px;height:46px;transform-origin:0 50%;transform:rotate(45deg);border-radius:12px 24px 24px 12px;
background:linear-gradient(180deg,#5A463E,#3B2A24 60%);}}
.l{{position:absolute;left:300px;top:10px;width:520px;height:520px;border-radius:50%;border:15px solid #3B2A24;background:#FFFEFB;
box-shadow:0 14px 30px #3B2A2440,inset 0 0 0 5px #E9D8CB,inset 0 0 36px #C9735A22;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:7px;font-size:25px;font-weight:500;white-space:nowrap}}
.l div{{height:43px;line-height:43px}}.l span[style]{{padding:3px 5px;border-radius:7px}}
.g{{position:absolute;left:346px;top:58px;width:130px;height:130px;border-radius:50%;border-top:9px solid #fff;opacity:.9;transform:rotate(-42deg)}}</style>
<div class="b"></div><div class="sh"></div><img class="p" src="p.png"><div class="h"></div><div class="l">{lines}</div>''', encoding="utf-8")
    edge = next(e for e in EDGE if Path(e).exists())
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / 'prof'}", "--force-device-scale-factor=2",
                    "--window-size=912,540", "--virtual-time-budget=6000", f"--screenshot={tmp / 'o.png'}", (tmp / "i.html").as_uri()],
                   check=True, capture_output=True, timeout=60)
    shutil.copyfile(tmp / "o.png", out)
    shutil.rmtree(tmp, ignore_errors=True)
    print("저장:", out)


if __name__ == "__main__":
    main()
