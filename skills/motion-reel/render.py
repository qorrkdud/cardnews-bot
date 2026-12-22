"""장면 JSON -> 세로 영상(mp4). 인터넷·추가 설치 없이 Edge(또는 Chrome)와 ffmpeg만 쓴다.

  py render.py 영상.json            영상 만들기
  py render.py 영상.json --preview  장면마다 한 장씩 모은 미리보기 PNG만 만들기 (빠름)
"""
import base64, json, os, shutil, socket, struct, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920


def find_browser():
    for root in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        for rel in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            if root and (Path(root) / rel).exists():
                return str(Path(root) / rel)
    sys.exit("Edge나 Chrome을 찾지 못했어요.")


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg를 찾지 못했어요.")


class Browser:
    """화면 없는 브라우저를 DevTools 연결(이 PC 안에서만)로 조종한다."""

    def __init__(self, page):
        self.tmp = tempfile.mkdtemp(prefix="motion-reel-")
        self.proc = subprocess.Popen(
            [find_browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
             "--allow-file-access-from-files", "--remote-debugging-port=0", f"--user-data-dir={self.tmp}", page],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.id, self.sock, self.last = 0, None, None
        port_file = Path(self.tmp) / "DevToolsActivePort"
        end = time.time() + 30
        while time.time() < end:
            try:
                port = int(port_file.read_text().split()[0])
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5))
                url = next(t["webSocketDebuggerUrl"] for t in tabs if t["type"] == "page" and t["url"].startswith("file:"))
                break
            except (OSError, ValueError, IndexError, StopIteration):
                time.sleep(0.2)
        else:
            self.close()
            sys.exit("브라우저를 열지 못했어요. 다시 한 번 실행해 주세요.")
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        path = url.split(str(port), 1)[1]
        self.sock.sendall((f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        self.f = self.sock.makefile("rb")
        if b"101" not in self.f.readline():
            self.close()
            sys.exit("브라우저 연결에 실패했어요.")
        while self.f.readline().strip():
            pass

    def _recv(self):
        data = b""
        while True:
            b1, b2 = self.f.read(2)
            n = b2 & 127
            if n == 126:
                n = struct.unpack(">H", self.f.read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self.f.read(8))[0]
            part = self.f.read(n)
            if b1 & 15 in (0, 1, 2):
                data += part
                if b1 & 128:
                    return json.loads(data)

    def call(self, method, **params):
        self.id += 1
        msg = json.dumps({"id": self.id, "method": method, "params": params}).encode()
        n, mask = len(msg), os.urandom(4)
        head = b"\x81" + (bytes([128 | n]) if n < 126 else bytes([128 | 126]) + struct.pack(">H", n) if n < 65536
                          else bytes([128 | 127]) + struct.pack(">Q", n))
        self.sock.sendall(head + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(msg)))
        while True:
            r = self._recv()
            if r.get("id") == self.id:
                if "error" in r:
                    raise RuntimeError(f"{method}: {r['error']['message']}")
                return r["result"]

    def js(self, code):
        r = self.call("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise RuntimeError(d.get("exception", {}).get("description") or d["text"])
        return r["result"].get("value")

    def shot(self, t):
        if not self.js(f"render({t})") or self.last is None:  # 화면이 그대로면 앞 프레임을 다시 쓴다
            self.last = base64.b64decode(
                self.call("Page.captureScreenshot", format="jpeg", quality=95, optimizeForSpeed=True)["data"])
        return self.last

    def close(self):
        try:
            if self.sock:
                self.call("Browser.close")
        except (OSError, ValueError, RuntimeError):
            pass
        try:
            self.proc.wait(10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    src = Path(args[0]).resolve()
    data = json.loads(src.read_text(encoding="utf-8-sig"))

    def fix_photos(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "photo" and v:
                    p = src.parent / v
                    if not p.exists():
                        sys.exit(f"사진이 없어요: {p}")
                    o[k] = p.resolve().as_uri()
                else:
                    fix_photos(v)
        elif isinstance(o, list):
            for v in o:
                fix_photos(v)
    fix_photos(data["scenes"])

    fps = data.setdefault("fps", 30)
    ffmpeg = find_ffmpeg()
    page = src.with_name(f"_{src.stem}_render.html")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page.write_text((HERE / "template.html").read_text(encoding="utf-8").replace(
        "<script>", f"<script>window.DATA={blob};\n", 1), encoding="utf-8")
    b = None
    try:
        b = Browser(page.as_uri())
        b.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
        for _ in range(50):
            if b.js("typeof check") == "function":
                break
            time.sleep(0.1)
        else:
            sys.exit("장면을 그리지 못했어요. JSON의 type과 칸 이름을 확인해 주세요.")
        for w in b.js("check()"):
            print("[주의]", w)
        total, scenes = b.js("TOTAL"), b.js("SCENES")

        if "--preview" in sys.argv:
            out = src.with_name(src.stem + "_미리보기.png")
            shots = [b.shot(s + l - 0.3) for s, l in scenes]
            cols = min(4, len(shots))
            rows = -(-len(shots) // cols)
            cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-i", "-", "-vf",
                   f"scale=432:-1,tile={cols}x{rows}:padding=16:margin=16:color=0xDDD0C4", "-frames:v", "1", str(out)]
            subprocess.run(cmd, input=b"".join(shots), check=True)
        else:
            out = src.with_name(src.stem + ".mp4")
            n = round(total * fps)
            cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-"]
            if data.get("music"):
                music = src.parent / data["music"]
                if not music.exists():
                    sys.exit(f"음악 파일이 없어요: {music}")
                cmd += ["-stream_loop", "-1", "-i", str(music), "-af", f"volume=0.6,afade=t=out:st={max(0, total - 1.2)}:d=1.2",
                        "-c:a", "aac", "-b:a", "192k", "-t", str(total)]
            cmd += ["-vf", "scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17",
                    "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-movflags", "+faststart", str(out)]
            ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            for i in range(n):
                ff.stdin.write(b.shot(i / fps))
                if i % (fps * 3) == 0:
                    print(f"{i * 100 // n}%", flush=True)
            ff.stdin.close()
            if ff.wait():
                sys.exit("영상으로 묶는 중에 문제가 생겼어요.")
        print("완성:", out)
    finally:
        if b:
            b.close()
        page.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
