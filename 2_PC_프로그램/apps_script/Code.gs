/**
 * Warband Calendar — 모바일 웹 페이지 (구글 앱스 스크립트)
 *
 * PC 프로그램이 구글 드라이브의 'WarbandCalendar' 폴더에 올린
 *   viewer.html  (폰 화면)
 *   calendar.json (일정·공대원 응답 데이터)
 * 을 읽어서 보여 줍니다. PC가 꺼져 있어도 열려요.
 *
 * 설치: 이 코드를 통째로 붙여 넣고 → 배포 → 새 배포 → 유형 '웹 앱'
 *       실행 사용자: 나 / 액세스 권한: 나만  → 배포 → 나온 주소를 폰에서 열기
 * 화면은 PC 프로그램이 viewer.html 을 새로 올릴 때 같이 바뀌므로 이 코드는 다시 고칠 필요가 없어요.
 */
var SCRIPT_VERSION = 1;          // 이 코드가 바뀌면 PC 프로그램이 '코드 다시 붙여넣기'를 안내해요
var FOLDER_NAME = 'WarbandCalendar';

function findFile_(name) {
  var best = null;
  var folders = DriveApp.getFoldersByName(FOLDER_NAME);
  while (folders.hasNext()) {
    var files = folders.next().getFilesByName(name);
    while (files.hasNext()) {
      var f = files.next();
      if (!best || f.getLastUpdated() > best.getLastUpdated()) best = f;
    }
  }
  return best;
}

function getData() {
  var f = findFile_('calendar.json');
  if (!f) return { error: '구글 드라이브에서 WarbandCalendar/calendar.json 을 찾지 못했어요. PC 프로그램에서 "Google Drive 동기화"를 켜 주세요.' };
  var data = JSON.parse(f.getBlob().getDataAsString('UTF-8'));
  data.driveUpdated = f.getLastUpdated().getTime();
  data.scriptVersion = SCRIPT_VERSION;
  return data;
}

function doGet() {
  var page = findFile_('viewer.html');
  if (!page) {
    return HtmlService.createHtmlOutput(
      '<div style="font:16px sans-serif;padding:24px;color:#333">구글 드라이브에서 <b>WarbandCalendar/viewer.html</b> 을 찾지 못했어요.<br>' +
      'PC 프로그램의 <b>모바일 연동 → Google Drive 동기화</b>를 켜고 <b>지금 저장</b>을 눌러 주세요.</div>');
  }
  var html = page.getBlob().getDataAsString('UTF-8');
  var json = JSON.stringify(getData()).replace(/</g, '\\u003c');
  // 함수로 바꿔 넣어야 데이터 안의 '$&' 같은 글자가 망가지지 않음
  html = html.replace('/*__WC_DATA__*/', function () { return 'window.WC_DATA = ' + json + ';'; });
  return HtmlService.createHtmlOutput(html)
    .setTitle('WB 달력')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover')
    .addMetaTag('apple-mobile-web-app-capable', 'yes');
}
