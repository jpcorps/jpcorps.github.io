#!/usr/bin/env python3
"""매일 글 쓰기와 티스토리 게시가 제대로 됐는지 감시한다. (표준 라이브러리만 사용)

GitHub Actions(.github/workflows/watchdog.yml)가 매일 10:00 KST 에 돌린다.
노트북이 꺼져 있어도 동작하고, 로그인이 필요 없다. 티스토리는 공개 RSS 만 읽는다.

검사:
  A. 오늘(KST) 날짜의 테크니컬 아트 글이 저장소에 있는가
  B. 최근 3일치 테크니컬 아트 글의 제목이 티스토리 RSS 에 있는가

문제가 있으면 종료 코드 1 을 내고, --issue 를 주면 GitHub 이슈도 연다(같은 날 같은 종류는 한 번만).
이슈가 열리면 저장소 주인에게 GitHub 알림 메일이 간다.

사용:
  python automation/watchdog.py                 # 검사만
  python automation/watchdog.py --issue         # 문제가 있으면 이슈도 연다 (gh CLI 필요)
  python automation/watchdog.py --today 2026-12-04   # 시험용: 오늘 날짜를 바꿔 본다
"""
import argparse
import datetime as dt
import html
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "content" / "posts"
RSS_URL = "https://chulin28ho.tistory.com/rss"
CATEGORY = "테크니컬 아트"
CHECK_DAYS = 3  # 티스토리 반영 여부를 볼 기간(일)


def read_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    fm = {}
    if not m:
        return fm
    for line in m.group(1).splitlines():
        kv = re.match(r"^(title|date|categories|draft):\s*(.*)$", line)
        if kv:
            fm[kv.group(1)] = kv.group(2).strip()
    return fm


def unquote(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        s = s[1:-1]
    return s.replace('\\"', '"')


def ta_posts() -> list[dict]:
    """2026년 이후 테크니컬 아트 글 (날짜 내림차순)."""
    out = []
    for p in sorted(POSTS.glob("2026-*.md")):
        fm = read_front_matter(p)
        if CATEGORY not in fm.get("categories", ""):
            continue
        if fm.get("draft", "false").lower() == "true":
            continue
        try:
            d = dt.datetime.fromisoformat(unquote(fm["date"]))
        except (KeyError, ValueError):
            continue
        out.append({"file": p.name, "title": unquote(fm.get("title", "")), "date": d.astimezone(KST).date()})
    out.sort(key=lambda x: x["date"], reverse=True)
    return out


def norm(s: str) -> str:
    # 티스토리 RSS 제목은 &amp;mdash; 처럼 이중으로 이스케이프돼 있어서 더 안 변할 때까지 푼다.
    prev = None
    while prev != s:
        prev, s = s, html.unescape(s)
    return re.sub(r"\s+", "", s).lower()


def tistory_titles() -> list[str]:
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "jpcorps-watchdog"})
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read().decode("utf-8", errors="replace")
    return [norm(t) for t in re.findall(r"<item>.*?<title>(.*?)</title>", xml, re.S)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", help="YYYY-MM-DD (시험용)")
    ap.add_argument("--issue", action="store_true", help="문제가 있으면 GitHub 이슈를 연다")
    ap.add_argument("--force", action="store_true", help="아침 8시 전에도 A 검사를 한다")
    args = ap.parse_args()

    now = dt.datetime.now(KST)
    today = dt.date.fromisoformat(args.today) if args.today else now.date()
    posts = ta_posts()
    alerts = []  # (종류, 제목, 본문)

    # A. 오늘 글이 있는가 (아침 8시 전이면 아직 이르니 건너뜀)
    if args.today or args.force or now.hour >= 8:
        if not any(p["date"] == today for p in posts):
            last = posts[0] if posts else None
            last_line = f"- 가장 최근 글: {last['date']} {last['file']}\n" if last else "- 글이 하나도 없습니다.\n"
            alerts.append((
                "no-post",
                f"{today} 오늘 글이 안 올라왔어요",
                "저장소에 오늘 날짜의 테크니컬 아트 글이 없습니다.\n"
                + last_line
                + "확인할 것: 노트북이 켜져 있고 Claude 앱이 실행 중인지, 예약 작업이 '일시 중지'가 아닌지, 작업 실행 기록의 에러.",
            ))

    # B. 최근 글이 티스토리에 있는가
    try:
        titles = tistory_titles()
    except Exception as e:  # RSS 를 못 읽으면 검사를 못 한 것이므로 알린다
        alerts.append(("rss-error", f"{today} 티스토리 RSS 를 읽지 못했어요", f"{type(e).__name__}: {e}"))
        titles = None
    if titles is not None:
        since = today - dt.timedelta(days=CHECK_DAYS - 1)
        missing = [p for p in posts if since <= p["date"] <= today and norm(p["title"]) not in titles]
        # 오늘 글은 아직 티스토리에 안 올라갔어도 노트북이 올릴 시간(아침 10시 전)일 수 있다. 10시 이후 실행이 전제.
        if missing:
            lines = "\n".join(f"- {p['date']} {p['title']} ({p['file']})" for p in missing)
            alerts.append((
                "no-tistory",
                f"{today} 티스토리에 안 올라간 글이 있어요",
                f"블로그에는 있는데 티스토리 RSS 에 제목이 없는 글:\n{lines}\n\n"
                "확인할 것: 티스토리 로그인이 풀렸는지(노트북 창에서 카카오 로그인 필요), "
                "노트북 로그 %LOCALAPPDATA%\\jpcorps-tistory\\logs\\날짜.log. "
                "급하면 Claude 세션에서 '티스토리에 글 올려 줘' 라고 하면 됩니다.",
            ))

    if not alerts:
        print(f"[{today}] 정상: 오늘 글 있음, 최근 {CHECK_DAYS}일 글이 티스토리에 모두 있음.")
        return 0

    for kind, title, body in alerts:
        print(f"[경고] {title}\n{body}\n")
        if args.issue:
            open_issue(kind, title, body, today)
    return 1


def open_issue(kind: str, title: str, body: str, today: dt.date) -> None:
    """같은 날 같은 종류의 열린 이슈가 있으면 새로 열지 않는다."""
    full_title = f"[감시] {title}"
    try:
        found = subprocess.run(
            ["gh", "issue", "list", "--state", "open", "--search", f'"{full_title}" in:title', "--json", "title"],
            capture_output=True, text=True, check=True,
        ).stdout
        if full_title in found:
            print(f"이미 열린 이슈가 있어 건너뜀: {full_title}")
            return
        subprocess.run(
            ["gh", "issue", "create", "--title", full_title, "--body", body + "\n\n(automation/watchdog.py 가 자동으로 연 이슈입니다. 해결되면 닫아 주세요.)"],
            check=True,
        )
    except Exception as e:
        print(f"이슈를 열지 못함: {e}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
