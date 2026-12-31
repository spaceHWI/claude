// 사전 설문 웹 폼 → 구글 시트
// 웹 페이지(GitHub Pages)가 보낸 응답을 응답 시트의 폼별 탭에 한 줄씩 쌓습니다.
// 배포: [배포] → [새 배포] → 유형 "웹 앱" → 실행 계정 "나", 액세스 권한 "모든 사용자"
var SHEET_ID = '1TAt5fQPo7tdf_hLqXXwLMYpKps76T3LgxIzVes_U8DE';
// 워크숍 신청이 들어오면 이 주소로 알림 메일을 보내요.
var NOTIFY_TO = 'spacehwi@gmail.com';
// 폼마다 [탭 이름, 열 목록]. 열 = [키, 시트 머리글], 순서 = 시트 열 순서. build.py 가 survey.json 들을 보고 채웁니다.
var FORMS = {
  'offline': { tab: '웹폼 응답', cols: [
    ['session', '어느 세션을 신청하셨나요?'],
    ['name', '이름'],
    ['insta', '인스타그램 아이디'],
    ['thu_date', '목요 워크숍에 참석할 날짜를 골라 주세요.'],
    ['online_when', '온라인 세션에 참여할 수 있는 요일과 시간대를 모두 골라 주세요.'],
    ['online_dates', '특히 좋은 날짜나 안 되는 날짜가 있으면 적어 주세요.'],
    ['ai', '지금 쓰는 AI를 모두 골라 주세요.'],
    ['freq', 'AI를 얼마나 자주 쓰시나요?'],
    ['plan_ChatGPT', '쓰고 있는 AI별 요금제를 골라 주세요. [ChatGPT]'],
    ['plan_Claude', '쓰고 있는 AI별 요금제를 골라 주세요. [Claude]'],
    ['plan_Gemini', '쓰고 있는 AI별 요금제를 골라 주세요. [Gemini]'],
    ['where', '클로드는 어디서 쓰시나요? 모두 골라 주세요.'],
    ['job', '어떤 일을 하고 계신가요?'],
    ['pain', 'AI를 쓰다가 답답했던 점을 모두 골라 주세요.'],
    ['learn', '가장 배우고 싶은 것을 2개까지 골라 주세요.'],
    ['make', 'AI를 활용해 어떤 콘텐츠를 만들고 싶으세요?'],
    ['prep', '사전 준비물 체크리스트'],
    ['focus', '워크숍에서 중점적으로 배우고 싶은 AI 활용법이 있다면 남겨 주세요.']
  ] }
};

// 회차 값 → 정원. 0 이면 마감. build.py 가 survey.json 을 보고 채웁니다.
var LIMITS = {
  '03 서귀포 세션 · 1/4(월) 13:00~16:00 · 스톤 서귀포': 12,
  '04 온라인 세션 · 1월 · 일정 협의': 10,
  '01 제주시 세션 · 12/20(일) 14:00~17:00 · 이루다 잉글리시': 0,
  '02 사계 세션 · 12/23(수) 17:00~20:00 · 오피스제주 사계점 1층 세미나실': 0
};

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    var F = FORMS[d.form || 'offline'];
    if (!F) return out({ ok: false, error: 'unknown form' });
    if (d.website) return out({ ok: true }); // 스팸 봇이 숨은 칸을 채운 경우: 저장하지 않음
    if (!d.session || !d.name) return out({ ok: false, error: 'missing' });
    var lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      var sh = tab_(F);
      if (LIMITS.hasOwnProperty(d.session)) {
        var names = taken_(sh, d.session); // 이미 신청한 사람이 다시 내는 건 받아요
        if (LIMITS[d.session] === 0 || (!names[key_(d.name)] && Object.keys(names).length >= LIMITS[d.session])) return out({ ok: false, error: 'full' });
      }
      // 머리글 이름으로 칸을 찾아 넣어요. 시트에 직접 만든 열(예: 입금여부)은 비워 두고, 없는 머리글은 맨 끝에 새로 만들어요.
      var head = sh.getRange(1, 1, 1, Math.max(sh.getLastColumn(), 1)).getValues()[0].map(String);
      var row = head.map(function () { return ''; });
      row[0] = new Date();
      F.cols.forEach(function (c) {
        var v = String(d[c[0]] == null ? '' : d[c[0]]).slice(0, 2000);
        if (/^[=+\-@]/.test(v)) v = "'" + v; // 수식으로 실행되지 않게
        var i = head.indexOf(c[1]);
        if (i < 0) { i = head.length; head.push(c[1]); row.push(''); sh.getRange(1, i + 1).setValue(c[1]).setFontWeight('bold'); }
        row[i] = v;
      });
      sh.appendRow(row);
    } finally { lock.releaseLock(); }
    try { notify_(d); } catch (err) { console.error('알림 메일 실패: ' + err); } // 메일이 실패해도 신청은 저장됨
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  }
}

function key_(name) { return 'n:' + String(name).replace(/\s+/g, ''); }

// 그 회차의 신청자(이름 기준, 한 사람은 한 번). 입금여부에 취소·테스트·불참이라고 적은 줄은 빼요.
function taken_(sh, session) {
  var rows = sh.getDataRange().getValues();
  var head = rows[0].map(String);
  var s = head.indexOf('어느 세션을 신청하셨나요?'), n = head.indexOf('이름'), p = head.indexOf('입금여부');
  var names = {};
  rows.slice(1).forEach(function (r) {
    if (String(r[s]) === session && !(p >= 0 && /취소|테스트|불참/.test(String(r[p])))) names[key_(r[n])] = true;
  });
  return names;
}

function notify_(d) {
  var v = function (k) { return String(d[k] == null ? '' : d[k]).slice(0, 500) || '(없음)'; };
  var online = String(d.session).indexOf('온라인') >= 0;
  var when = online ? ['가능한 요일·시간대: ' + v('online_when'), '좋은/안 되는 날짜: ' + v('online_dates')] : [];
  if (d.thu_date) when.push('참석 날짜: ' + v('thu_date'));
  MailApp.sendEmail(NOTIFY_TO,
    '[워크숍 신청] ' + v('name').replace(/\s+/g, ' ').slice(0, 50) + ' · ' + v('session').split(' · ')[0].slice(0, 30),
    ['이름: ' + v('name'),
     '연락처: ' + v('insta'),
     '세션: ' + v('session')].concat(when, ['',
     '응답 시트: https://docs.google.com/spreadsheets/d/' + SHEET_ID + '/edit']).join('\n'));
}

// 편집기에서 한 번 실행: 메일 보내기 권한을 승인하고 시험 메일을 보냅니다.
function testMail() { notify_({ name: '알림 시험', insta: '@playhwi', session: '03 서귀포 세션 (시험 메일이에요, 실제 신청 아님)' }); }

// 주소를 브라우저로 열었을 때 살아 있는지 확인용
// 폼 화면은 여기서 회차별 신청 수를 받아 와요(이름 같은 개인 정보는 보내지 않음).
function doGet() {
  var seats = {}, sh = tab_(FORMS.offline);
  for (var k in LIMITS) if (LIMITS[k] > 0) seats[k] = Object.keys(taken_(sh, k)).length;
  return out({ ok: true, alive: true, seats: seats });
}

function tab_(F) {
  var ss = SpreadsheetApp.openById(SHEET_ID);
  var sh = ss.getSheetByName(F.tab);
  if (!sh) {
    sh = ss.insertSheet(F.tab);
    sh.appendRow(['타임스탬프'].concat(F.cols.map(function (c) { return c[1]; })));
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, F.cols.length + 1).setFontWeight('bold');
  }
  return sh;
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// 배포 전에 편집기에서 한 번 실행: 시트 권한을 승인하고 폼별 탭을 만듭니다.
function setup() { for (var k in FORMS) tab_(FORMS[k]); Logger.log('OK ' + SpreadsheetApp.openById(SHEET_ID).getUrl()); }
