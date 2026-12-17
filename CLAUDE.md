# jpcorps.github.io

"대충 살아가는 게임개발자"(jpcorps.com) 블로그. Hugo + hugo-theme-stack, main 에 push 하면 GitHub Actions 가 GitHub Pages 로 배포한다.

- `content/posts/` 의 글 대부분(2천여 편)은 이글루스 백업이다. 수정하거나 지우지 않는다.
- JP 가 "깃허브 보고 이어서 해"처럼 말하면 `git pull` 후 `automation/HANDOFF.md`(직전 세션이 어디까지 했고 뭐가 남았는지)를 읽고 이어간다.
- 테크니컬 아트 소개글을 쓸 때는 `automation/WRITING_GUIDE.md` 를 먼저 읽고 그대로 따른다.
- 작업 전에 `automation/NOTES.md`(세션 간 공유 작업 노트: 지금까지 올린 글, 알게 된 함정과 요령)를 읽는다. 새로 알게 된 것은 거기에 덧붙인다.
- "티스토리에 글 올려 줘" 처럼 이 블로그 글을 티스토리(chulin28ho.tistory.com)에 올리라는 요청을 받으면, 먼저 `automation/TISTORY_CROSSPOST.md` 를 읽고 그 방법대로 한다. 컴퓨터가 바뀌어도 같은 방식이다.
  - **배치 파일(`.bat`)을 만들거나 JP 에게 수동 터미널 실행을 시키지 말고 끝까지 자동으로 처리한다.**
  - 어느 PC 에서든 `python automation/tistory_autopost.py --file <content/posts/...md>` 로 바로 올릴 수 있다(`%LOCALAPPDATA%\jpcorps-tistory\cookies.json` 재사용). 로그인이 풀려 있고 에이전트 셸이 Windows 숨김 데스크톱(`exebox-...`)에서 돌고 있어도, 스크립트가 자동으로 실제 화면(`WinSta0\Default`)에 Chrome 로그인 창을 띄워 JP 로그인 직후 바로 발행까지 이어서 끝낸다.
  - 스크립트를 쓸 수 없는 환경에서 손으로 올릴 때만 Chrome(Claude in Chrome 도구, `mcp__claude-in-chrome__*` 를 ToolSearch 로 불러 씀)으로 올린다. 도구가 정말 없으면 오류 내용을 JP 에게 그대로 알린다.
- **매일 글 쓰기는 2026-12-17 부터 Claude 메인 채팅의 클라우드 루틴이 맡는다(매일 09:41 KST).** JP 요청("클라우드로 올려줘", 노트북에서 자꾸 실패해서). 루틴은 `automation/DAILY_POST_TASK.md` 대로 글을 써서 push 하고, 그날 데일리 글이 이미 저장소에 있으면 건너뛴다. 티스토리와 트윗은 자동으로 올리지 않고 JP 확인 뒤 따로 올린다.
  - 노트북 예약 작업은 쓰지 않는다. 노트북에 예약이 남아 있으면 꺼야 같은 글이 두 번 올라가지 않는다(끄는 건 JP 몫).
  - 노트북 설정(새로 하거나 다시 할 때): JP 가 "automation/LAPTOP_SETUP.md 읽고 그대로 해"라고 하면 그 문서대로 한다.
  - 티스토리 게시는 GitHub Actions(`.github/workflows/tistory.yml`)로도 할 수 있다(2026-12-09). Secret `TISTORY_COOKIES` 가 있고 `automation/TISTORY_BY_CI` 파일이 있으면 Actions 가 맡고 노트북은 쉰다. 자세한 건 `TISTORY_CROSSPOST.md` 의 'GitHub Actions 로 올리기'.
  - 클라우드 루틴은 2026-11-29 에 껐다가 2026-12-17 JP 요청으로 다시 켰다. 데스크톱 등 다른 PC 에는 예약을 만들지 않는다(같은 글이 두 번 올라갈 수 있다).
  - JP 가 어떤 글인지 말하지 않았으면 문서의 "어떤 글을 올릴지 정하기" 대로 **아직 티스토리에 안 올린 글을 번호 목록으로 추천하고, JP 가 번호로 고른 글만** 올린다. 번호를 받기 전에는 발행하지 않는다.
- 테마는 서브모듈(`themes/hugo-theme-stack`)이다. 테마 파일을 직접 고치지 말고 `layouts/` 에서 덮어쓴다.
- 이글루스 백업 글은 이미지 수천 장을 포함하므로 clone 은 `--depth 1` 로 한다.
