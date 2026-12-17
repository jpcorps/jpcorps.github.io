# 매일 글 쓰기 예약 작업의 지시문

2026-12-17 부터 Claude 메인 채팅의 클라우드 루틴이 매일 09:41 KST 에 이 지시문으로 돈다(JP 요청, 노트북에서 자꾸 실패해서). 그날 데일리 글이 이미 있으면 건너뛴다.
클라우드에서는 티스토리 자동 게시(`tistory_autopost.py`)를 돌리지 않는다. 티스토리·트윗은 JP 확인 뒤 따로 올린다. 아래 노트북 관련 줄은 예전 기록이다(`LAPTOP_SETUP.md`).
예약 작업에는 아래 '지시문' 부분을 그대로 넣는다.

---

## 지시문

jpcorps.com("대충 살아가는 게임개발자", GitHub 저장소 jpcorps/jpcorps.github.io)에 오늘의 테크니컬 아트 글 한 편을 써서 올리고, 바로 티스토리에도 올리는 작업입니다. 필자는 JP 입니다.

1. 이 PC 의 저장소 폴더(`LAPTOP_SETUP.md` 에서 정한 곳, 기본 `%USERPROFILE%\Documents\jpcorps.github.io`)에서 `git pull --ff-only` 합니다. 폴더가 없으면 `git clone --depth 1 https://github.com/jpcorps/jpcorps.github.io` (이미지가 수천 장이라 반드시 --depth 1).
2. 저장소의 CLAUDE.md, automation/NOTES.md, automation/WRITING_GUIDE.md, automation/requests.md, automation/sources.md, automation/covered.md 를 읽고, 지침의 '모범 예시' 글도 읽어 톤을 맞춥니다. WRITING_GUIDE.md 가 이 작업의 규칙입니다 (JP 말투, 맥락부터, 일반 독자 눈높이로 쉽게, 그림 넣기, 저작권 원칙, 작업 사정을 본문에 쓰지 않기).
3. 글감 정하기: automation/requests.md 에 JP 의 요청 항목이 있으면 맨 위 항목을 그대로 씁니다. 없을 때만 웹 검색과 웹 페이지 읽기로 sources.md 의 소스와 그 밖의 곳에서 후보를 찾고, covered.md 에 없는 원문 중 지침 기준으로 가장 좋은 하나를 골라 끝까지 읽습니다. 읽을 수 없는 원문(접속 차단, 유료벽)은 고르지 않습니다.
4. 지침의 구성·그림 규칙과 front matter 형식대로 content/posts/YYYY-MM-DD-영문-슬러그.md 를 씁니다. 날짜는 오늘(Asia/Seoul) 기준, 시각은 07:30:00+09:00. 직접 만든 그림·코드는 실제로 실행해서 확인한 것만 싣습니다.
5. 지침의 '검토' 항목대로 스스로 검토하고 고칩니다.
6. covered.md 에 한 줄을 추가하고, 요청 글이었다면 requests.md 에서 그 항목을 지웁니다. 새로 알게 된 것은 NOTES.md 에 덧붙입니다.
7. **push 전에 시각을 확인합니다.** 07:30 KST 전이면 07:31 이 넘을 때까지 기다립니다(미래 날짜 글은 배포에서 빠진다, NOTES.md 참고). 저장소에 설정된 git 사용자 이름·이메일 그대로 "post: <한국어 제목>" 커밋을 만들고 main 에 push 합니다. push 가 거절되면 `git pull --rebase` 후 한 번 더 시도합니다.
8. **티스토리에 바로 올립니다.** 저장소 폴더에서 아래를 실행합니다. 이 명령은 따로 떠서 돌고 바로 끝납니다.
   `python automation/tistory_autopost.py --background --wait-deploy 30 --login-wait 720`
   - 배포가 끝나 원본이 열릴 때까지 기다렸다가 공개 발행하고, NOTES.md 에 기록하고 push 합니다.
   - 티스토리 로그인이 풀려 있으면 노트북에 로그인 창을 띄우고 12시간 기다립니다. JP 가 로그인하면 바로 올라갑니다.
   - 결과는 Windows 알림과 `%LOCALAPPDATA%\jpcorps-tistory\logs\날짜.log` 로 남습니다. 이 세션은 결과를 기다리지 않습니다.
9. 마지막에 올린 글 제목, 원문(또는 요청 글이라는 사실), 고른 이유를 세 줄로 보고하고, 티스토리 게시를 시작했다고 한 줄 덧붙입니다. 글을 끝내 쓰지 못했거나 push 에 실패했다면 그 사실과 이유를 분명히 보고하고, 억지로 품질 낮은 글을 올리지 않습니다. (글을 못 올렸으면 8번도 하지 않습니다.)

이글루스 백업 글(content/posts 의 기존 글)은 절대 수정하거나 지우지 않습니다.
