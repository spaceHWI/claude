# 새 행사용 설문 만들기

이 저장소를 복사해 다른 행사·프로젝트의 사전 설문을 만드는 순서입니다. 🙋 표시는 HWI가 직접 눌러야 하는 단계예요(구글 권한 승인 같은 것).

## 파일 구성
- `survey.json`: 바꿀 것은 전부 여기 있어요. 행사 제목, 회차(날짜·장소·색), 문항, 안내 상자(참가비·계좌 등), 완료 문구, 응답 시트 ID.
- `template.html`: 디자인(Pretendard, 검정 글씨, 8px 여백, 모노 → 회차 색 전환). 보통은 안 건드려요.
- `build.py`: `survey.json` + `template.html` → `index.html`, 그리고 `apps-script/Code.gs`의 시트 ID·탭 이름·열 목록을 맞춰요.
- `assets/hero.svg`: 제목 옆 그림. 다른 그림으로 바꿔도 돼요(선 색은 `currentColor`).
- `og.png`: 링크 미리보기 이미지(1200×630).
- `config.js`: 응답을 받을 Apps Script 웹 앱 주소.

## 순서
1. **저장소 복사**: 이 저장소에서 새 저장소를 만들어요(공개여야 GitHub Pages가 무료). 이름이 곧 링크 끝부분이에요(`spacehwi.github.io/이름/`).
2. **응답 시트 준비**: 구글 시트를 하나 만들거나 기존 시트를 쓰고, 주소의 `/d/` 뒤 ID를 `survey.json`의 `sheet_id`에 넣어요. 응답은 `sheet_tab` 이름의 탭에 쌓여요(없으면 자동으로 생겨요).
3. **설정 고치기**: `survey.json`의 `url`, 제목, 회차, 문항, 안내 상자, 완료 문구를 바꾸고 `python3 build.py` 실행.
   - 회차가 하나면 `sessions`에 하나만 두면 돼요. 색은 회차마다 `color`. `time`은 비워도 돼요(예: 일정 협의).
   - 회차마다 안내가 다르면(예: 온라인은 참가비 없음) 그 회차에 `notice`를 따로 넣어요. 그 회차를 고르면 그 상자가 보이고 완료 화면에도 그대로 나와요. `notice`가 없는 회차는 기본 `notice`를 써요.
   - 문항 종류: `check`(여러 개) · `radio`(하나) · `grid`(표, key는 `plan`) · `text` · `para`. `other: true`면 기타 칸, `max`는 최대 선택 수.
   - 이름(필수)·인스타그램 아이디(선택)는 02번에 고정이에요.
4. **Apps Script 만들기**: script.google.com → 새 프로젝트 → `apps-script/Code.gs` 내용을 붙여 넣고 저장 → 함수 `setup` 실행.
   - 🙋 처음 실행할 때 "권한 검토 → 계정 선택 → 고급 → (프로젝트 이름)(으)로 이동 → 허용".
5. **웹 앱 배포**: 배포 → 새 배포 → 유형 "웹 앱", 실행 계정 "나", 액세스 "모든 사용자" → 나온 URL을 `config.js`에 `window.SURVEY_ENDPOINT = '주소';`로 넣어요.
   - 나중에 Code.gs를 고치면 배포 → 배포 관리 → 연필 → 버전 "새 버전" → 배포. 그래야 같은 주소로 바뀐 코드가 돌아요.
6. **GitHub Pages 켜기**: 저장소 Settings → Pages → Branch `main`, `/ (root)` → Save. 1분쯤 뒤 링크가 열려요.
7. **미리보기 이미지**: `og.png`를 행사에 맞게 바꿔요(1200×630, 글자는 가운데 쪽에).
8. **실제 제출 확인**: 링크를 열어 테스트로 한 번 내고 시트에 한 줄 생기는지 본 뒤, 그 줄은 지워요.
9. **미리보기 캐시 새로 고치기**(페이지 반영 후 10분쯤 지나서):
   - 카카오톡: developers.kakao.com/tool/debugger/sharing → URL 입력 → 캐시 초기화 → 메타 정보 조회.
   - 인스타·페이스북: developers.facebook.com/tools/debug → URL 입력 → 다시 스크랩.
10. 신청자에게 보내기 전에 날짜·요일·시간·장소·계좌를 한 번 더 확인해요.

## 알아 둘 것
- 한 저장소에 폼을 여러 개 둘 수도 있어요: 하위 폴더에 `survey.json`(다른 `form_id`, 보통 다른 `sheet_tab`)을 두고 `build.py`를 돌리면 `폴더/index.html`이 생기고, Code.gs의 `FORMS`에 폼별 탭·열이 들어가요. Code.gs를 고쳤으니 새 버전으로 다시 배포해요.
- 응답 저장은 Apps Script가 HWI 계정 권한으로 해요. 신청자는 로그인 없이 낼 수 있어요.
- 이름 칸 등에 `=`, `+`, `-`, `@`로 시작하는 글은 시트에서 수식으로 돌지 않게 앞에 `'`를 붙여 저장해요.
- 숨은 칸(스팸 방지)을 채운 제출은 저장하지 않아요.
- GitHub Pages는 바뀐 내용이 최대 10분 늦게 보일 수 있어요.
