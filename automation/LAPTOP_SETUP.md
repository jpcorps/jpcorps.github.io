# 노트북(항시 켜 두는 PC) 설정

> 2026-12-17: 매일 글은 클라우드 루틴으로 옮겼다(JP 요청). 이 문서는 예전 기록이다. 노트북 예약은 꺼 둔다. `CLAUDE.md` 참고.

JP 가 노트북의 Claude(데스크톱 앱 Code 탭)에게 **"automation/LAPTOP_SETUP.md 읽고 그대로 해"** 라고 하면 이 문서대로 한다.
목표: 매일 아침 노트북이 글을 써서 jpcorps.com 에 올리고, 이어서 티스토리에도 바로 올린다. JP 가 할 일은 로그인 창이 떠 있을 때 로그인하는 것뿐이다.

(2026-11-29 데스크톱에서 정함. 클라우드 루틴은 껐고, 데스크톱의 예약도 지웠다. 이 일은 노트북 한 대에서만 돈다.)

## 0. 이 세션 준비

- 이 문서를 아직 저장소 밖에서 읽고 있다면(GitHub 에서 읽은 경우 등), 먼저 저장소를 받는다:
  `git clone --depth 1 https://github.com/jpcorps/jpcorps.github.io "%USERPROFILE%\Documents\jpcorps.github.io"`
  이미 있으면 `git pull --ff-only`. 그리고 세션 작업 폴더를 그 폴더로 옮긴다.
- 이 PC 에서 push 가 되는지 본다: `git push --dry-run`. 안 되면 JP 에게 GitHub 로그인을 부탁한다(Git Credential Manager 창). Claude 는 비밀번호·토큰을 넣지 않는다.
- git 사용자 이름·이메일이 비어 있으면(`git config user.name`) JP 에게 물어서 이 저장소에만 설정한다(`git config user.name ...`). 공개 저장소이므로 파일에는 적지 않는다.

## 1. 프로그램

- Python 3.10 이상, Google Chrome 이 있는지 본다. 없으면 JP 에게 설치를 부탁한다(또는 `winget install Python.Python.3.13`, `winget install Google.Chrome` 를 JP 확인 뒤 실행).
- `pip install playwright pyyaml`
  - Chrome 을 쓸 수 없으면 `python -m playwright install chromium` 후 `tistory_autopost.py` 의 `channel="chrome"` 을 지운다.

## 2. 티스토리 로그인 (JP 가 직접)

- `python automation/tistory_autopost.py --login` 을 백그라운드로 실행 → 노트북에 Chrome 창이 뜬다.
- JP 에게 "뜬 창에서 카카오 로그인해 주세요. '로그인 상태 유지'를 켜 주세요"라고 말한다. 로그인되면 창이 스스로 닫히고 로그에 '로그인 확인, 쿠키 저장.' 이 찍힌다.
- 로그인 정보는 `%LOCALAPPDATA%\jpcorps-tistory\` 에만 있다. 저장소에 넣지 않는다.

## 3. 시험 (발행 안 함)

- `python automation/tistory_autopost.py --dry-run --file content/posts/<가장 최근 테크니컬 아트 글>.md`
- 로그 끝에 `dry-run: 발행 창에서 '공개 발행' 버튼까지 확인하고 취소한다.` 가 나오면 통과. 실패하면 로그를 JP 에게 보여 주고 `TISTORY_CROSSPOST.md` 의 함정 목록을 본다.

## 4. 예약 두 개

1. **매일 글 쓰기 (Claude 예약 작업).** 데스크톱 앱의 예약 작업 도구(`create_scheduled_task`)로 만든다.
   - 이름: `jpcorps 테크니컬 아트 하루 한 편`
   - 시각: 매일 07:17 (노트북 시간대가 서울인지 먼저 확인. 아니면 KST 07:17 에 맞게 바꾼다)
   - 작업 폴더: 이 저장소
   - 지시문: `automation/DAILY_POST_TASK.md` 의 '지시문' 부분 전체
   - 권한: 파일 수정, git push, python 실행이 막히지 않게 한다(JP 에게 auto 모드 등 확인).
   - 이미 같은 이름의 작업이 있으면 새로 만들지 말고 그 작업을 고친다.
2. **티스토리 안전망 (Windows 작업 스케줄러).** 글 쓰기 세션이 8번을 못 했을 때를 위한 것.
   `powershell -ExecutionPolicy Bypass -File automation\tistory_autopost_task.ps1`  (매일 08:00)
   같은 PC 에서는 잠금 파일 때문에 둘이 겹쳐도 한 번만 올라간다.

## 5. 노트북이 깨어 있게

- Claude 데스크톱 앱이 켜져 있어야 예약 작업이 돈다. Windows 시작 시 앱이 뜨는지 JP 에게 확인한다.
- 전원 설정에서 '절전 모드 안 함'(전원 연결 시)인지 JP 에게 확인한다. 바꾸는 건 JP 가 한다.

## 6. 기록

- `automation/NOTES.md` 의 '알게 된 것'에 `- YYYY-MM-DD 노트북 설정 완료 (PC 이름)` 한 줄을 덧붙이고 commit, push 한다.
- JP 에게 다음 실행 시각(내일 07:17)과, 로그인 창이 뜨면 로그인만 하면 된다는 것을 알려 준다.

## 하지 않는 것

- 클라우드 루틴(trig_01DYE2T2tp1LLuHajWfrsVkB)을 다시 켜지 않는다. 켜면 노트북과 같은 날 글이 두 편 나올 수 있다.
- 다른 PC 에 같은 예약을 만들지 않는다. 옮길 때는 예전 PC 에서 `tistory_autopost_task.ps1 -Remove` 하고 Claude 예약 작업도 지운다.
- 로그인, 비밀번호, 캡차는 Claude 도 스크립트도 대신 하지 않는다.
