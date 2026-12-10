"""jpcorps.com 테크니컬 아트 글을 티스토리(chulin28ho.tistory.com)에 자동으로 올린다.

TISTORY_CROSSPOST.md 의 손 절차를 Playwright 로 옮긴 것이다.

    python automation/tistory_autopost.py --login        # 처음 한 번: 창이 뜨면 JP 가 카카오 로그인
    python automation/tistory_autopost.py                # 새 글이 있으면 공개 발행 (작업 스케줄러가 매일 부름)
    python automation/tistory_autopost.py --dry-run      # 발행 직전까지만 하고 취소
    python automation/tistory_autopost.py --file content/posts/2026-11-21-xxx.md   # 특정 글
    python automation/tistory_autopost.py --include-backlog   # 예전에 안 올린 글까지
    python automation/tistory_autopost.py --ci           # GitHub Actions 용(.github/workflows/tistory.yml)

- 로그인·비밀번호는 스크립트가 다루지 않는다. 로그인 정보(브라우저 프로필, 쿠키)는
  %LOCALAPPDATA%\\jpcorps-tistory 에만 두고 이 저장소(public)에는 절대 넣지 않는다.
- 로그인이 풀려 있으면 로그인 창을 띄우고 JP 가 로그인할 때까지 기다린다(기본 30분).
- 검사(그림이 다 뜨는지, 코드 블록 글자 수, 태그)가 하나라도 틀리면 발행하지 않고 알린다.
- 기본은 '이미 올린 가장 최근 글보다 새로운 글'만 올린다. 밀린 글은 --include-backlog 나 --file 로.

- --ci: GitHub Actions 에서 돈다. 쿠키는 환경 변수 TISTORY_COOKIES(저장소 Secret, cookies.json 내용 그대로)에서
  읽고, 로그인이 풀려 있으면 기다리지 않고 종료 코드 2 로 끝난다(Actions 실패 메일 + 감시 이슈로 알게 됨).
- automation/TISTORY_BY_CI 파일이 저장소에 있으면 티스토리 자동 게시는 Actions 담당이다.
  그때 노트북 실행(--ci 없이, --file 없이)은 아무것도 안 하고 끝난다(같은 글이 두 번 올라가지 않게).
  Actions 가 처음으로 발행에 성공하면 이 파일을 스스로 만든다. 노트북으로 되돌리려면 이 파일을 지운다.

종료 코드: 0 성공(올릴 글 없음 포함), 1 오류, 2 로그인 필요(시간 초과).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import traceback
import urllib.request
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

BLOG = "chulin28ho"
BLOG_URL = f"https://{BLOG}.tistory.com"
NEWPOST_URL = f"{BLOG_URL}/manage/newpost"
POSTS_URL = f"{BLOG_URL}/manage/posts/"
SITE = "https://jpcorps.com"
CATEGORY = "테크니컬 아트"
KST = dt.timezone(dt.timedelta(hours=9))

REPO = Path(__file__).resolve().parent.parent
NOTES = REPO / "automation" / "NOTES.md"
POSTS_DIR = REPO / "content" / "posts"
POSTED_RE = re.compile(r"^\s+- (\d{4}-\d{2}-\d{2}) (.+?) → /(\d+)(?:\s.*)?$")   # 뒤에 (메모) 가 붙어도 읽는다
NOTES_ANCHOR = "- 이후 글은"
CI_FLAG = REPO / "automation" / "TISTORY_BY_CI"
CI = False   # --ci 로 켜짐

DATA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "jpcorps-tistory"
PROFILE_DIR = DATA_DIR / "profile"
COOKIE_FILE = DATA_DIR / "cookies.json"
LOG_DIR = DATA_DIR / "logs"

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8")
    except Exception:
        pass

_log_file = None


def log(msg: str) -> None:
    line = f"[{dt.datetime.now(KST):%Y-%m-%d %H:%M:%S}] {msg}"
    print(line, flush=True)
    if _log_file:
        _log_file.write(line + "\n")
        _log_file.flush()


def notify(title: str, body: str) -> None:
    """Windows 알림 풍선. 실패해도 무시."""
    if CI:
        log(f"[알림] {title}: {body}")
        return
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing;"
        "$n=New-Object System.Windows.Forms.NotifyIcon; $n.Icon=[System.Drawing.SystemIcons]::Information;"
        f"$n.BalloonTipTitle={json.dumps(title)}; $n.BalloonTipText={json.dumps(body)};"
        "$n.Visible=$true; $n.ShowBalloonTip(15000); Start-Sleep -Seconds 15; $n.Dispose()"
    )
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception:
        pass


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 실패: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


# ---------------------------------------------------------------- 글 고르기

def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def read_post(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    try:
        fm = yaml.safe_load(text.split("---", 2)[1]) or {}
    except Exception:
        return None
    date = fm.get("date")
    if isinstance(date, str):
        date = dt.datetime.fromisoformat(date)
    if isinstance(date, dt.date) and not isinstance(date, dt.datetime):
        date = dt.datetime.combine(date, dt.time(), KST)
    if date is not None and date.tzinfo is None:
        date = date.replace(tzinfo=KST)
    slug = fm.get("slug") or path.stem
    return {
        "path": path,
        "title": str(fm.get("title", "")),
        "date": date,
        "draft": bool(fm.get("draft", False)),
        "categories": fm.get("categories") or [],
        "tags": [str(t) for t in (fm.get("tags") or [])],
        "url": f"{SITE}/posts/{slug}/",
    }


def posted_from_notes() -> list[tuple[str, str, int]]:
    out = []
    for line in NOTES.read_text(encoding="utf-8").splitlines():
        m = POSTED_RE.match(line)
        if m:
            out.append((m.group(1), norm(m.group(2)), int(m.group(3))))
    return out


def pick_posts(args, tistory_titles: set[str]) -> list[dict]:
    if args.file:
        p = read_post((REPO / args.file).resolve() if not Path(args.file).is_absolute() else Path(args.file))
        if not p:
            raise RuntimeError(f"front matter 를 못 읽음: {args.file}")
        return [p]

    posted = posted_from_notes()
    posted_titles = {t for _, t, _ in posted} | tistory_titles
    newest = max((d for d, _, _ in posted), default="0000-00-00")
    now = dt.datetime.now(KST)

    cands = []
    for f in sorted(POSTS_DIR.glob("*.md")):
        head = f.read_text(encoding="utf-8", errors="ignore")[:1500]
        if CATEGORY not in head:          # 이글루스 백업 글은 빨리 건너뛴다
            continue
        p = read_post(f)
        if not p or p["draft"] or CATEGORY not in p["categories"] or not p["date"]:
            continue
        if p["date"] > now:               # 아직 배포 안 된 예약 글
            continue
        if norm(p["title"]) in posted_titles:
            continue
        if not args.include_backlog and p["date"].strftime("%Y-%m-%d") <= newest:
            continue
        cands.append(p)
    cands.sort(key=lambda p: p["date"])   # 오래된 것부터 (연재 순서)
    return cands[: args.max]


WAIT_DEPLOY_MIN = 20
LOCK_FILE = DATA_DIR / "run.lock"


def acquire_lock() -> bool:
    """한 PC 에서 한 번에 하나만 돈다. 로그인을 몇 시간 기다리는 동안 08:00 예약 실행이 겹쳐도 두 번 올리지 않게."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(LOCK_FILE, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.time()}".encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                pid, started = LOCK_FILE.read_text().split()
                alive = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True,
                                       text=True).stdout.count(pid) > 0
                if alive and time.time() - float(started) < 14 * 3600:
                    return False
            except Exception:
                pass
            LOCK_FILE.unlink(missing_ok=True)   # 죽은 실행이 남긴 잠금
    return False


def release_lock() -> None:
    try:
        if LOCK_FILE.read_text().split()[0] == str(os.getpid()):
            LOCK_FILE.unlink()
    except Exception:
        pass


def wait_url(url: str, minutes: int) -> bool:
    deadline = time.time() + minutes * 60
    while True:
        if url_ok(url):
            return True
        if time.time() >= deadline:
            return False
        log(f"원본이 아직 안 열림(배포 중?). 30초 뒤 다시 본다: {url}")
        time.sleep(30)


def url_ok(url: str) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


# ---------------------------------------------------------------- 브라우저

def launch(pw, headless: bool):
    if CI:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1400, "height": 900}, locale="ko-KR",
                                  timezone_id="Asia/Seoul")
        raw = os.environ.get("TISTORY_COOKIES", "").strip()
        if raw:
            try:
                ctx.add_cookies(json.loads(raw))
            except Exception as e:
                log(f"TISTORY_COOKIES 를 못 읽음: {e}")
        return ctx
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    ctx = pw.chromium.launch_persistent_context(
        str(PROFILE_DIR), channel="chrome", headless=headless,
        viewport={"width": 1400, "height": 900}, locale="ko-KR",
    )
    # 티스토리 로그인 쿠키는 세션 쿠키라 브라우저를 닫으면 프로필에서 사라진다. 따로 저장해 둔 걸 되살린다.
    if COOKIE_FILE.exists():
        try:
            ctx.add_cookies(json.loads(COOKIE_FILE.read_text(encoding="utf-8")))
        except Exception as e:
            log(f"쿠키 복원 실패(무시): {e}")
    return ctx


def save_cookies(ctx) -> None:
    if CI:
        return   # Actions 에서는 Secret 을 바꿀 수 없으니 저장하지 않는다
    far = time.time() + 365 * 24 * 3600
    cookies = []
    for c in ctx.cookies():
        if not any(d in c["domain"] for d in ("tistory.com", "kakao.com")):
            continue
        if c.get("expires", -1) in (-1, None) or c["expires"] <= 0:
            c["expires"] = far
        cookies.append(c)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    COOKIE_FILE.write_text(json.dumps(cookies, ensure_ascii=False), encoding="utf-8")


def logged_in(page) -> bool:
    page.goto(NEWPOST_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)
    return page.url.startswith(BLOG_URL + "/manage")


def _current_desktop_name() -> str:
    """Windows 에서 현재 스레드가 속한 데스크톱 이름을 돌려준다(예: 'Default', 'exebox-...')."""
    if sys.platform != "win32":
        return "Default"
    try:
        import ctypes
        u32 = ctypes.windll.user32
        k32 = ctypes.windll.kernel32
        hdesk = u32.GetThreadDesktop(k32.GetCurrentThreadId())
        buf = ctypes.create_unicode_buffer(256)
        need = ctypes.c_ulong(0)
        if u32.GetUserObjectInformationW(hdesk, 2, buf, 512, ctypes.byref(need)):
            return buf.value
    except Exception:
        pass
    return "Default"


def _login_on_default_desktop(timeout_min: int) -> bool:
    """숨김 데스크톱(예: 에이전트 샌드박스 exebox-...)에서 돌 때 실제 화면(WinSta0\\Default)으로 로그인 창을 띄운다."""
    import ctypes
    from ctypes import wintypes

    class STARTUPINFOW(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR), ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD), ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD), ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD), ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD), ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.POINTER(ctypes.c_byte)),
            ("hStdInput", wintypes.HANDLE), ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]

    class PROCESS_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD),
        ]

    si = STARTUPINFOW()
    si.cb = ctypes.sizeof(si)
    si.lpDesktop = "WinSta0\\Default"
    si.dwFlags = 0x00000001  # STARTF_USESHOWWINDOW
    si.wShowWindow = 1       # SW_SHOWNORMAL
    pi = PROCESS_INFORMATION()
    cmd = f'"{sys.executable}" "{Path(__file__).resolve()}" --login --login-wait {timeout_min}'
    ok = ctypes.windll.kernel32.CreateProcessW(
        None, ctypes.create_unicode_buffer(cmd), None, None, False,
        0x00000010, None, str(REPO), ctypes.byref(si), ctypes.byref(pi),
    )
    if not ok:
        log(f"WinSta0\\Default 로그인 창 실행 실패 (err={ctypes.windll.kernel32.GetLastError()})")
        return False
    log(f"숨김 데스크톱 감지 → 실제 화면(WinSta0\\Default)에 로그인 창을 띄웠다(PID={pi.dwProcessId}).")
    ctypes.windll.kernel32.WaitForSingleObject(pi.hProcess, (timeout_min + 2) * 60 * 1000)
    code = wintypes.DWORD()
    ctypes.windll.kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(pi.hProcess)
    ctypes.windll.kernel32.CloseHandle(pi.hThread)
    return code.value == 0


def wait_for_login(pw, timeout_min: int) -> bool:
    """보이는 창을 띄워 JP 가 로그인하길 기다린다. Claude 도 스크립트도 비밀번호를 넣지 않는다."""
    desk = _current_desktop_name()
    if sys.platform == "win32" and desk.lower() != "default":
        return _login_on_default_desktop(timeout_min)
    ctx = launch(pw, headless=False)
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(f"https://www.tistory.com/auth/login?redirectUrl={NEWPOST_URL}")
    notify("티스토리 로그인 필요", "열린 창에서 카카오로 로그인해 주세요. ('로그인 상태 유지'를 켜 두면 오래 갑니다)")
    log(f"로그인 창을 띄웠다. {timeout_min}분 기다린다.")
    deadline = time.time() + timeout_min * 60
    ok = False
    last_report = 0.0
    while time.time() < deadline:
        # 카카오 로그인은 새 탭/창으로 갈 수 있으니 모든 탭의 주소를 본다. 여기서는 페이지를 옮기지 않는다.
        urls = []
        for pg in list(ctx.pages):
            try:
                urls.append(pg.url)
            except Exception:
                pass
        if any(u.startswith(BLOG_URL + "/manage") for u in urls):
            ok = True
            break
        if time.time() - last_report > 60:
            log(f"로그인 기다리는 중… 열린 탭: {urls}")
            last_report = time.time()
        try:
            page.wait_for_timeout(2000)       # time.sleep 은 Playwright 이벤트 처리를 멈춰서 주소가 안 바뀐다
        except Exception:
            time.sleep(2)
    if ok:
        page.wait_for_timeout(3000)           # 리다이렉트 뒤 쿠키가 다 박힐 때까지
        save_cookies(ctx)
        log("로그인 확인, 쿠키 저장.")
    ctx.close()
    return ok


def on_dialog(dialog) -> None:
    msg = dialog.message
    # 임시저장 글 복구 팝업은 '취소'(새 글을 쓰는 거니까). 나머지(HTML 모드 전환 확인 등)는 '확인'.
    if any(k in msg for k in ("임시", "저장된", "이어서")):
        log(f"대화상자 취소: {msg[:60]}")
        dialog.dismiss()
    else:
        log(f"대화상자 확인: {msg[:60]}")
        dialog.accept()


FETCH_JS = """async (url) => {
  const t = await (await fetch(url, {cache: 'no-store'})).text();
  const d = new DOMParser().parseFromString(t, 'text/html');
  const a = d.querySelector('.article-content');
  if (!a) return null;
  a.querySelectorAll('[src],[href]').forEach(e => ['src','href'].forEach(k => {
    const v = e.getAttribute(k);
    if (v && v.startsWith('/') && !v.startsWith('//')) e.setAttribute(k, 'https://jpcorps.com' + v);
  }));
  a.querySelectorAll('[srcset]').forEach(e => e.removeAttribute('srcset'));
  return {title: d.title, html: a.innerHTML,
          imgs: [...a.querySelectorAll('img')].map(i => i.getAttribute('src')),
          pre: [...a.querySelectorAll('pre')].map(p => p.textContent.length)};
}"""

FILL_JS = """(x) => {
  const t = document.querySelector('#post-title-inp');
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(t, x.title);
  t.dispatchEvent(new Event('input', {bubbles: true}));
  t.dispatchEvent(new Event('change', {bubbles: true}));
  const ed = tinymce.get('editor-tistory');
  ed.setContent(x.html); ed.save();
  const b = ed.getBody();
  return {title: t.value, imgs: b.querySelectorAll('img').length,
          pre: [...b.querySelectorAll('pre')].map(p => p.textContent.length)};
}"""

IMG_CHECK_JS = """async (srcs) => Promise.all(srcs.map(s => new Promise(res => {
  const i = new Image(); const to = setTimeout(() => res([s, 0]), 20000);
  i.onload = () => { clearTimeout(to); res([s, i.naturalWidth]); };
  i.onerror = () => { clearTimeout(to); res([s, 0]); };
  i.src = s;
})))"""

VERIFY_JS = """async ([num]) => {
  const t = await (await fetch('/' + num, {cache: 'no-store'})).text();
  const d = new DOMParser().parseFromString(t, 'text/html');
  return {og: d.querySelector('meta[property="og:title"]')?.content || '',
          imgs: [...d.querySelectorAll('img')].filter(i => (i.getAttribute('src') || '').includes('jpcorps.com')).length,
          pre: d.querySelectorAll('pre').length};
}"""


def tistory_titles(page) -> set[str]:
    page.goto(POSTS_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)
    titles = page.evaluate(
        f"""() => [...document.querySelectorAll('a[href*="{BLOG}.tistory.com/"]')].map(a => a.textContent)"""
    )
    return {norm(t) for t in titles if norm(t)}


def publish_one(page, post: dict, dry_run: bool) -> tuple[int, str] | None:
    log(f"글: {post['title']}  ({post['url']})")
    if not wait_url(post["url"], WAIT_DEPLOY_MIN):
        raise RuntimeError(f"원본 주소가 {WAIT_DEPLOY_MIN}분 기다려도 안 열림(배포 실패?): {post['url']}")

    page.goto(NEWPOST_URL, wait_until="domcontentloaded")
    page.wait_for_selector("#post-title-inp", timeout=30000)
    page.wait_for_function("() => window.tinymce && tinymce.get('editor-tistory')", timeout=30000)
    page.wait_for_timeout(1500)

    src = page.evaluate(FETCH_JS, post["url"])
    if not src:
        raise RuntimeError("원본에서 .article-content 를 못 찾음")
    if norm(src["title"]) != norm(post["title"]):
        log(f"주의: 페이지 제목과 front matter 제목이 다름 → 페이지 제목 사용: {src['title']}")

    # HTML 모드
    # 메뉴 항목이 화면 배치에 따라 #editor-mode-html 또는 #editor-mode-html-tistory 이고, 숨은 사본도 있다.
    # 보이는 것만 누른다.
    html_item = page.locator("#editor-mode-html:visible, #editor-mode-html-tistory:visible")
    for opener in ("#editor-mode-layer-btn-open", "#editor-mode-layer-btn"):
        page.locator(opener).first.click()
        try:
            html_item.first.wait_for(state="visible", timeout=3000)
            break
        except PWTimeout:
            continue
    html_item.first.click()
    page.wait_for_timeout(1500)
    if page.evaluate("() => !document.querySelector('.CodeMirror') || !document.querySelector('.CodeMirror').offsetParent"):
        raise RuntimeError("HTML 모드로 안 바뀜")

    got = page.evaluate(FILL_JS, src)
    if got["imgs"] != len(src["imgs"]) or got["pre"] != src["pre"]:
        raise RuntimeError(f"본문 넣기 결과가 원본과 다름: 그림 {got['imgs']}/{len(src['imgs'])}, pre {got['pre']}/{src['pre']}")

    # 그림이 실제로 뜨는지
    loaded = page.evaluate(IMG_CHECK_JS, src["imgs"])
    bad = [s for s, w in loaded if not w]
    if bad:
        raise RuntimeError(f"안 뜨는 그림 {len(bad)}장: {bad}")

    # 태그
    if post["tags"]:
        tag_in = page.locator("#tagText")
        tag_in.scroll_into_view_if_needed()
        tag_in.click()
        for tag in post["tags"]:
            page.keyboard.type(tag + ",")
            page.wait_for_timeout(200)
        page_text = page.evaluate("() => document.body.innerText")
        missing = [t for t in post["tags"] if f"#{t}" not in page_text]
        if missing:
            raise RuntimeError(f"태그가 안 들어감: {missing}")

    page.evaluate("() => tinymce.get('editor-tistory').save()")
    log(f"검사 통과: 그림 {len(src['imgs'])}장, 코드 블록 {len(src['pre'])}개, 태그 {len(post['tags'])}개")

    # 발행 창
    # '완료' 첫 클릭에 발행 창이 안 뜰 때가 있다(손으로 할 때도 그랬다). 보일 때까지 몇 번 누른다.
    for attempt in range(4):
        page.locator("#publish-layer-btn").click()
        try:
            page.wait_for_selector("#publish-btn", state="visible", timeout=5000)
            break
        except PWTimeout:
            log(f"발행 창이 안 떠서 '완료'를 다시 누른다 ({attempt + 1})")
    else:
        raise RuntimeError("발행 창이 안 뜸")
    page.wait_for_timeout(800)

    # label[for=open20] 은 높이가 0 이라 Playwright 가 '안 보임'으로 본다. 라디오 버튼을 직접 누른다.
    page.check("#open20")
    page.wait_for_timeout(500)
    btn_text = page.inner_text("#publish-btn").strip()
    if "공개 발행" not in btn_text:
        raise RuntimeError(f"공개로 안 바뀜(버튼: {btn_text}). 발행하지 않음.")

    if dry_run:
        log(f"dry-run: 발행 창에서 '{btn_text}' 버튼까지 확인하고 취소한다.")
        page.click("#unpublish-btn")
        page.evaluate("""() => { const t = document.querySelector('#post-title-inp');
            Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(t,'');
            t.dispatchEvent(new Event('input',{bubbles:true})); tinymce.get('editor-tistory').setContent(''); }""")
        return None

    page.click("#publish-btn")
    page.wait_for_url("**/manage/posts/**", timeout=60000)
    page.wait_for_timeout(2000)

    title = src["title"]
    links = page.evaluate(
        f"""(t) => [...document.querySelectorAll('a[href*="{BLOG}.tistory.com/"]')]
              .filter(a => a.textContent.replace(/\\s+/g,' ').trim() === t).map(a => a.href)""",
        norm(title),
    )
    nums = [int(m.group(1)) for h in links if (m := re.search(r"tistory\.com/(\d+)", h))]
    if not nums:
        raise RuntimeError("발행은 된 것 같은데 글 목록에서 새 글 번호를 못 찾음. 직접 확인 필요.")
    num = max(nums)

    v = page.evaluate(VERIFY_JS, [num])
    # VERIFY_JS 는 jpcorps.com 그림만 센다(원문 출처 그림은 다른 주소라 빼고 비교)
    own_imgs = sum(1 for s in src["imgs"] if "jpcorps.com" in (s or ""))
    if norm(v["og"]) != norm(title) or v["imgs"] != own_imgs or v["pre"] < len(src["pre"]):
        raise RuntimeError(f"발행된 글 /{num} 검증 실패: {v}")
    log(f"발행 완료: {BLOG_URL}/{num}  (그림 {v['imgs']}장, pre {v['pre']}개)")
    return num, title


def record(post: dict, title: str, num: int) -> None:
    git("pull", "--ff-only")
    lines = NOTES.read_text(encoding="utf-8").splitlines(keepends=True)
    new = f"  - {post['date']:%Y-%m-%d} {title} → /{num}\n"
    idx = next((i for i, l in enumerate(lines) if l.startswith(NOTES_ANCHOR)), None)
    if idx is None:
        raise RuntimeError("NOTES.md 에서 '- 이후 글은' 줄을 못 찾음")
    lines.insert(idx, new)
    NOTES.write_text("".join(lines), encoding="utf-8")
    git("add", str(NOTES.relative_to(REPO)))
    if CI and not CI_FLAG.exists():
        CI_FLAG.write_text("이 파일이 있으면 티스토리 자동 게시는 GitHub Actions(tistory.yml) 담당이다.\n"
                           "노트북 tistory_autopost.py 는 --file 없이 부르면 아무것도 안 한다.\n"
                           "노트북으로 되돌리려면 이 파일을 지운다.\n", encoding="utf-8")
        git("add", str(CI_FLAG.relative_to(REPO)))
        log("Actions 첫 발행 성공: TISTORY_BY_CI 를 만들어 노트북 자동 게시를 멈춘다.")
    git("commit", "-m", f"티스토리 자동 게시 기록: {title} → /{num}")
    try:
        git("push")
    except RuntimeError:
        git("pull", "--rebase")
        git("push")
    log("NOTES.md 기록 commit, push 완료.")


# ---------------------------------------------------------------- main

def main() -> int:
    global _log_file, WAIT_DEPLOY_MIN
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--login", action="store_true", help="로그인 창만 띄우고 로그인되면 끝낸다")
    ap.add_argument("--dry-run", action="store_true", help="발행 창까지만 하고 취소한다")
    ap.add_argument("--file", help="이 글 하나만 올린다 (content/posts/....md)")
    ap.add_argument("--include-backlog", action="store_true", help="예전에 안 올린 글도 후보에 넣는다")
    ap.add_argument("--max", type=int, default=3, help="한 번에 올릴 최대 글 수 (기본 3)")
    ap.add_argument("--show", action="store_true", help="브라우저 창을 보이게 한다")
    ap.add_argument("--login-wait", type=int, default=30, help="로그인 기다리는 시간(분)")
    ap.add_argument("--no-pull", action="store_true", help="시작할 때 git pull 하지 않는다")
    ap.add_argument("--wait-deploy", type=int, default=20,
                    help="원본 주소가 200 이 될 때까지 기다리는 시간(분). push 직후 부를 때 배포를 기다린다")
    ap.add_argument("--ci", action="store_true",
                    help="GitHub Actions 용: 쿠키는 TISTORY_COOKIES 환경 변수, 로그인 대기·잠금·Windows 알림 없음")
    ap.add_argument("--background", action="store_true",
                    help="자기 자신을 따로 띄우고 바로 끝난다(글 쓰는 세션이 로그인 대기에 묶이지 않게)")
    args = ap.parse_args()
    global CI
    CI = args.ci

    if args.background:
        argv = [a for a in sys.argv[1:] if a != "--background"]
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        pyw = Path(sys.executable).with_name("pythonw.exe")
        exe = str(pyw) if pyw.exists() else sys.executable
        proc = subprocess.Popen([exe, str(Path(__file__).resolve()), *argv], cwd=REPO,
                                creationflags=flags, close_fds=True)
        print(f"백그라운드로 시작함 (pid {proc.pid}). 로그: {LOG_DIR}")
        return 0

    if CI:
        WAIT_DEPLOY_MIN = args.wait_deploy
        return run(args)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    _log_file = open(LOG_DIR / f"{dt.datetime.now(KST):%Y-%m-%d}.log", "a", encoding="utf-8")
    WAIT_DEPLOY_MIN = args.wait_deploy

    if not args.login and not acquire_lock():
        log("다른 실행이 이미 돌고 있다(로그인 대기 중일 수 있음). 이번 실행은 그냥 끝낸다.")
        return 0
    try:
        return run(args)
    finally:
        if not args.login:
            release_lock()


def run(args) -> int:
    with sync_playwright() as pw:
        if args.login:
            return 0 if wait_for_login(pw, args.login_wait) else 2

        try:
            if not args.no_pull:
                git("pull", "--ff-only")
            if not CI and not args.file and CI_FLAG.exists():
                log("automation/TISTORY_BY_CI 가 있다: 티스토리 게시는 GitHub Actions 담당이라 노트북은 쉰다.")
                return 0

            ctx = launch(pw, headless=not args.show)
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            if not logged_in(page):
                ctx.close()
                log("로그인이 풀려 있다.")
                if CI:
                    log("Actions 에서는 로그인할 수 없다. 노트북에서 --login 으로 다시 로그인하고 "
                        "cookies.json 을 저장소 Secret TISTORY_COOKIES 에 다시 넣어야 한다.")
                    return 2
                if not wait_for_login(pw, args.login_wait):
                    notify("티스토리 자동 게시 중단", "로그인을 못 해서 오늘 글을 올리지 못했어요.")
                    return 2
                ctx = launch(pw, headless=not args.show)
                page = ctx.pages[0] if ctx.pages else ctx.new_page()
            save_cookies(ctx)
            page.on("dialog", on_dialog)

            posts = pick_posts(args, set() if args.file else tistory_titles(page))
            if not posts:
                log("올릴 글이 없다.")
                ctx.close()
                return 0
            log(f"올릴 글 {len(posts)}편: " + " / ".join(p["title"] for p in posts))

            done = []
            for p in posts:
                res = publish_one(page, p, args.dry_run)
                if res:
                    num, title = res
                    record(p, title, num)
                    done.append(f"{title} → {BLOG_URL}/{num}")
            save_cookies(ctx)
            ctx.close()
            if done:
                notify("티스토리에 올렸어요", "\n".join(done)[:250])
            elif args.dry_run:
                notify("티스토리 dry-run 통과", f"{len(posts)}편 검사 통과 (발행 안 함)")
            return 0
        except Exception as e:
            log("오류: " + "".join(traceback.format_exception(e)))
            notify("티스토리 자동 게시 실패", str(e)[:250])
            return 1


if __name__ == "__main__":
    sys.exit(main())
