# 클로드 워크숍 사전 설문

오픈 워크숍 "클로드에게 영혼을 불어넣는 방법" 신청자용 사전 설문 페이지입니다.

- index.html: 설문 페이지(GitHub Pages로 배포). 처음엔 모노톤, 회차를 고르면 회차 색(01 살구 #ff9466, 02 마리골드 #ffa31a)으로 바뀝니다.
- config.js: 응답을 받을 Apps Script 웹 앱 주소.
- apps-script/Code.gs: 응답을 구글 시트 "웹폼 응답" 탭에 쌓는 Apps Script 웹 앱.

## 연결 방법
1. script.google.com에서 새 프로젝트를 만들고 Code.gs 내용을 붙여 넣습니다.
2. setup을 한 번 실행해 권한을 승인합니다.
3. 배포 → 새 배포 → 웹 앱, 실행 계정 "나", 액세스 "모든 사용자".
4. 나온 웹 앱 주소를 config.js에 window.SURVEY_ENDPOINT = "주소"; 로 넣습니다.
