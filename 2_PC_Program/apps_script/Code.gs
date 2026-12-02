/**
 * Warband Calendar — mobile web page (Google Apps Script)
 *
 * Reads the files the PC program puts in the 'WarbandCalendar' folder of your Google Drive:
 *   viewer.html   (the phone page)
 *   calendar.json (events and raid responses)
 * and shows them. Works while the PC is off.
 *
 * Setup: paste this whole file → Deploy → New deployment → type 'Web app'
 *        Execute as: Me / Who has access: Only myself → Deploy → open the URL on your phone.
 * The page itself updates whenever the PC program uploads a new viewer.html, so this code rarely needs to change.
 *
 * Warband Calendar — 모바일 웹 페이지 (구글 앱스 스크립트)
 * PC 프로그램이 구글 드라이브의 'WarbandCalendar' 폴더에 올린 viewer.html / calendar.json 을 읽어 보여 줘요.
 */
var SCRIPT_VERSION = 1;          // when this code changes, the PC program asks you to paste it again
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
  if (!f) {
    return { error: 'WarbandCalendar/calendar.json was not found in Google Drive. Turn on "Google Drive sync" in the PC program. ' +
                    '(구글 드라이브에서 WarbandCalendar/calendar.json 을 찾지 못했어요. PC 프로그램에서 "Google Drive 동기화"를 켜 주세요.)' };
  }
  var data = JSON.parse(f.getBlob().getDataAsString('UTF-8'));
  data.driveUpdated = f.getLastUpdated().getTime();
  data.scriptVersion = SCRIPT_VERSION;
  return data;
}

function doGet() {
  var page = findFile_('viewer.html');
  if (!page) {
    return HtmlService.createHtmlOutput(
      '<div style="font:16px sans-serif;padding:24px;color:#333">' +
      '<b>WarbandCalendar/viewer.html</b> was not found in Google Drive.<br>' +
      'In the PC program open <b>Mobile → Google Drive sync</b>, turn it on and press <b>Save now</b>.<br><br>' +
      '구글 드라이브에서 <b>WarbandCalendar/viewer.html</b> 을 찾지 못했어요.<br>' +
      'PC 프로그램의 <b>모바일 연동 → Google Drive 동기화</b>를 켜고 <b>지금 저장</b>을 눌러 주세요.</div>');
  }
  var html = page.getBlob().getDataAsString('UTF-8');
  var json = JSON.stringify(getData()).replace(/</g, '\\u003c');
  // replace through a function so '$&' and similar sequences inside the data stay intact
  html = html.replace('/*__WC_DATA__*/', function () { return 'window.WC_DATA = ' + json + ';'; });
  return HtmlService.createHtmlOutput(html)
    .setTitle('WB Calendar')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover')
    .addMetaTag('apple-mobile-web-app-capable', 'yes');
}
