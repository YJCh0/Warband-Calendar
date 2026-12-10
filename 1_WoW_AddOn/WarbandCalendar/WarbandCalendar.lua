local ADDON = ...

-- Language: decided at ADDON_LOADED (saved setting, otherwise the game client language).
-- The whole addon body (Main) runs after that, so every label is built in the right language.
local LANG = "en"
local KO = { -- English -> Korean
    ["\nAttending: "] = "\n참가: ",
    ["\n…and "] = "\n외 ",
    ["  (font file path e.g. Fonts\\2002B.TTF, or a game font name e.g. GameFontNormal)"] = "  (글꼴 파일 경로 예: Fonts\\2002B.TTF, 또는 게임 글꼴 이름 예: GameFontNormal)",
    ["  (title)"] = "  (제목)",
    ["  |cff9a9aa8(bench)|r"] = "  |cff9a9aa8(후보)|r",
    ["  |cffffd100(manual)|r"] = "  |cffffd100(수동 지정)|r",
    ["  ·  bench %d"] = "  ·  후보 %d명",
    [" (skipped %d week(s) too far from the viewed month — move to that month and copy again)"] = " (지금 보는 달에서 먼 %d주는 건너뜀 — 달을 넘긴 뒤 다시 복사하세요)",
    [" added."] = "명을 추가했어요.",
    [" event(s)"] = "개",
    [" invite(s) will be sent one by one..."] = "명을 차례로 초대해요...",
    [" min"] = "분 전",
    [" min, "] = "분, ",
    [" min|r"] = "분 후|r",
    [" more event(s) at the same time|r"] = "개 더 있어요|r",
    [" role"] = " 으로",
    [" until start\nInvited: "] = " 후 시작\n초대받은 캐릭터: ",
    [" |cff66ccff[tpl]|r"] = " |cff66ccff틀|r",
    [" · not answered yet\nInvited: "] = " · 아직 응답하지 않았어요\n초대받은 캐릭터: ",
    [" · title/location/time filled in"] = " · 제목/장소/시간도 채웠어요",
    ["%d-%02d"] = "%d년 %d월",
    ["%d-%02d-%02d  %02d:%02d"] = "%d년 %d월 %d일 %02d:%02d",
    ["%d/%d"] = "%d월 %d일",
    ["%d/%d  |cffff9f1a+%d|r"] = "%d월 %d일  |cffff9f1a+%d|r",
    ["%dh %dm"] = "%d시간 %d분",
    ["%dm"] = "%d분",
    ["%ds"] = "%d초",
    ["%s %d  %s %d  %s %d  |cffc9cdd8No reply %d|r  (%d)"] = "%s %d  %s %d  %s %d  |cffc9cdd8응답없음 %d|r  (총 %d명)",
    ["%s %d  (%s %d · %s %d · %s %d)"] = "%s %d명  (%s %d · %s %d · %s %d)",
    ["%s - last synced %s"] = "%s - 마지막 동기화 %s",
    ["%s => %s (difficulty ID %s)"] = "%s => %s (난이도 ID %s)",
    ["%s avg %s  ·  logs %d/%d"] = "%s 평균 %s  ·  로그 %d/%d명",
    ["%s ×%d  %s"] = "%s %d명 %s",
    ["%s%s  |cff9a9aa8%d|r"] = "%s%s  |cff9a9aa8%d명|r",
    ["%s%s  |cff9a9aa8all %d|r"] = "%s%s  |cff9a9aa8전원 %d|r",
    ["%s%s  |cff9a9aa8main %d|r"] = "%s%s  |cff9a9aa8주전 %d|r",
    ["'."] = "' 를 지웠어요.",
    [")"] = " 후)",
    ["+ New event"] = "+ 새 일정",
    [", %d failed (week %s). Press 'Copy weekly' again to resume from the failed week."] = ", %d주 실패(%s주차). '주간 복사'를 다시 누르면 실패한 주부터 이어서 해요.",
    ["11/2 20:00 Tuesday raid (Mythic)\nAttending: CharacterA, CharacterB"] = "11/2 20:00 화요 공대 (신화)\n참가: 캐릭터A, 캐릭터B",
    ["A preset with that name already exists."] = "같은 이름의 프리셋이 이미 있어요.",
    ["Accepted"] = "수락",
    ["Add"] = "추가",
    ["Add names (comma-separated, Name-Realm for other realms)"] = "이름 추가 (쉼표로 여러 명, 다른 서버는 이름-서버)",
    ["Alarm"] = "알람",
    ["Alert display time"] = "알림창 표시 시간",
    ["Alert sound"] = "알림 소리",
    ["Alert sound off"] = "알림 소리 끔",
    ["Alert sound on"] = "알림 소리 켬",
    ["Alerts before start: "] = "시작 전 알림: ",
    ["Alerts for events you attend (N minutes before, comma-separated)"] = "참가 일정 알림 (시작 N분 전, 쉼표로 구분)",
    ["Alerts for unanswered events (N minutes before)"] = "응답하지 않은 일정 알림 (시작 N분 전)",
    ["Alerts off"] = "알림 끔",
    ["Alerts on"] = "알림 켬",
    ["Alerts: Off"] = "알림: 끔",
    ["Alerts: On"] = "알림: 켬",
    ["All"] = "전체",
    ["All invites sent. (Already-invited players are skipped.)"] = "초대를 모두 보냈어요. (이미 초대된 사람은 무시돼요)",
    ["Attending"] = "참가 예정",
    ["Attending in the next 24 hours: "] = "앞으로 24시간 안의 참가 일정: ",
    ["Back to automatic"] = "자동으로 되돌리기",
    ["Background color"] = "배경색",
    ["Background opacity"] = "배경 불투명도",
    ["Black"] = "검정",
    ["Bold"] = "굵은 글꼴",
    ["Brown"] = "갈색",
    ["Can't load the font: "] = "글꼴을 불러올 수 없어요: ",
    ["Can't open the Blizzard calendar."] = "기본 달력을 열 수 없어요.",
    ["Cancel"] = "취소",
    ["Characters to invite (comma-separated · invited right after the event is created)"] = "초대할 캐릭터 (쉼표로 구분 · 새 일정을 만든 직후 자동으로 초대해요)",
    ["Check the date and time. (month 1-12, day within the month, hour 0-23, minute 0-59)"] = "날짜와 시간을 확인해 주세요. (월 1~12, 일은 그 달의 일수, 시 0~23, 분 0~59)",
    ["Classes (accepted): "] = "직업(수락): ",
    ["Classic"] = "클래식",
    ["Clear template"] = "틀 지우기",
    ["Close"] = "닫기",
    ["Confirm (counts as accepted)"] = "확정 (수락 처리)",
    ["Confirmed"] = "확정",
    ["Copy"] = "복사",
    ["Copy '%s' every week for the next %s weeks, same weekday and time?\n(The copies are real events. The calendar handles one at a time, so this takes a moment.)"] = "'%s' 일정을 앞으로 %s주 동안 매주 같은 요일·시간에 복사할까요?\n(복사본이 실제 일정으로 만들어져요. 달력이 한 번에 하나씩만 처리해서 시간이 조금 걸려요)",
    ["Copy weekly"] = "주간 복사",
    ["Couldn't change the lock. WoW may have blocked it. Change it in the Blizzard calendar."] = "잠금을 바꾸지 못했어요. 와우가 막은 것일 수 있어요. 기본 달력에서 바꿔 주세요.",
    ["Couldn't find the updated event. Refresh the calendar (right-click the minimap button)."] = "바뀐 일정을 달력에서 찾지 못했어요. 달력을 새로고침(미니맵 버튼 오른쪽 클릭)해 보세요.",
    ["Couldn't save. WoW may have blocked the addon from saving events. Use 'Open in Blizzard calendar'."] = "저장하지 못했어요. 와우가 애드온의 일정 저장을 막은 것일 수 있어요. '기본 달력에서 열기'를 사용해 주세요.",
    ["Create / edit event"] = "일정 만들기 / 수정",
    ["Created by: "] = "만든 캐릭터: ",
    ["Current expansion only: Off"] = "현재 확장팩만 보기: 끔",
    ["Current expansion only: On"] = "현재 확장팩만 보기: 켬",
    ["Custom   |cff888888"] = "사용자 지정   |cff888888",
    ["Custom font file path (empty = default, Enter to apply)"] = "글꼴 파일 경로 직접 입력 (비우면 기본, 엔터로 적용)",
    ["DPS"] = "딜",
    ["Damage numbers"] = "데미지 글꼴",
    ["Date (year / month / day)"] = "날짜 (년 / 월 / 일)",
    ["Declined"] = "거절",
    ["Delete"] = "삭제",
    ["Delete this event?\n%s"] = "이 일정을 삭제할까요?\n%s",
    ["Deleted preset '"] = "프리셋 '",
    ["Description"] = "설명 (초청 메모)",
    ["Difficulty in title: "] = "제목에서 읽은 난이도: ",
    ["Difficulty mismatch · location %s / title %s"] = "난이도가 달라요 · 장소 %s / 제목 %s",
    ["Drag: move"] = "드래그: 위치 이동",
    ["Dungeon"] = "던전",
    ["Each press cycles the difficulty colors.\nLeft-click: open calendar · right-click: close"] = "누를 때마다 난이도별 색이 바뀌어요.\n왼쪽 클릭: 달력 열기 · 오른쪽 클릭: 닫기",
    ["Edit event"] = "일정 수정",
    ["Enter a number of 0 or more."] = "0 이상의 숫자를 입력해 주세요.",
    ["Enter a preset name."] = "프리셋 이름을 입력해 주세요.",
    ["Enter a title."] = "제목을 입력해 주세요.",
    ["Enter numbers, e.g. 1440, 180"] = "숫자를 입력해 주세요. 예: 1440, 180",
    ["Enter numbers, e.g. 60, 10"] = "숫자를 입력해 주세요. 예: 60, 10",
    ["Error: "] = "오류: ",
    ["Event created. Opening its details in a moment."] = "새 일정을 만들었어요. 잠시 뒤 세부 창으로 이동해요.",
    ["Event deleted."] = "일정을 삭제했어요.",
    ["Event details"] = "일정 보기",
    ["Event location: "] = "일정에 지정된 장소: ",
    ["Event locked. The display updates in a moment."] = "일정을 잠갔어요. 잠시 뒤 표시가 바뀌어요.",
    ["Event unlocked. The display updates in a moment."] = "잠금을 풀었어요. 잠시 뒤 표시가 바뀌어요.",
    ["Event updated. Opening its details in a moment."] = "일정을 수정했어요. 잠시 뒤 세부 창으로 이동해요.",
    ["Events are kept apart by event ID (default)"] = "일정 ID로 구분해서 따로 봐요 (기본)",
    ["Events with the same title and time are merged (old behavior)"] = "제목·시간이 같은 일정을 하나로 합쳐서 봐요 (예전 방식)",
    ["Everyone in the preset is already invited."] = "프리셋 인원이 모두 이미 초대돼 있어요.",
    ["Fix basis"] = "기준 고치기",
    ["Font size offset"] = "글자 크기 보정",
    ["Fri"] = "금",
    ["Game default"] = "게임 기본",
    ["Gray"] = "회색",
    ["Green"] = "녹색",
    ["Healer"] = "힐",
    ["Heroic"] = "영웅",
    ["Invite"] = "초대",
    ["Invite preset"] = "프리셋 인원 초대",
    ["Invited"] = "초대됨",
    ["Later"] = "나중에",
    ["Left-click: open/close calendar"] = "왼쪽 클릭: 달력 열기/닫기",
    ["Load preset"] = "프리셋 불러오기",
    ["Loaded preset '%s'. %d to invite%s"] = "프리셋 '%s' 를 불러왔어요. 초대 %d명%s",
    ["Lock"] = "잠금",
    ["Log basis is automatic again (the event's location)."] = "로그 기준을 자동(일정에 지정된 장소)으로 되돌렸어요.",
    ["Log basis set to '%s'."] = "로그 기준을 '%s' 로 정했어요.",
    ["Log basis: "] = "로그 기준: ",
    ["Log score basis"] = "로그 점수 기준",
    ["Main"] = "주전",
    ["Make moderator"] = "관리자 지정",
    ["Meeting"] = "모임",
    ["Members"] = "인원",
    ["Minimal"] = "미니멀",
    ["Minimap button hidden"] = "미니맵 버튼 숨김",
    ["Minimap button shown"] = "미니맵 버튼 표시",
    ["Modern"] = "모던",
    ["Mon"] = "월",
    ["Move to bench"] = "후보로 내리기",
    ["Move to main"] = "주전으로 올리기",
    ["Mythic"] = "신화",
    ["Name"] = "이름",
    ["Nameplates"] = "이름표 글꼴",
    ["Navy"] = "남색",
    ["Needs reply"] = "응답 필요",
    ["Neon"] = "네온",
    ["New invite"] = "새 일정 초대",
    ["New preset"] = "새 프리셋",
    ["New preset "] = "새 프리셋 ",
    ["No role"] = "역할 없음",
    ["No scores for this raid, showing %s scores"] = "이 레이드 점수가 없어 %s 점수로 보여 줘요",
    ["Nobody accepted or is tentative, so nothing was saved."] = "수락·미정한 사람이 없어서 저장하지 않았어요.",
    ["Nobody accepted, so nothing was saved."] = "수락한 사람이 없어서 저장하지 않았어요.",
    ["None"] = "없음",
    ["Normal"] = "일반",
    ["Not signed up"] = "미신청",
    ["Not supported by this client: "] = "이 클라이언트에서는 지원하지 않는 기능이에요: ",
    ["You left the event. It was removed from your calendar only; it stays for everyone else."] = "일정에서 빠졌어요. 내 달력에서만 사라지고, 다른 사람들의 일정은 그대로예요.",
    ["Leave this event?\n%s\n\nIt is removed from your calendar only. The event stays for everyone else."] = "이 일정에서 빠질까요?\n%s\n\n내 달력에서만 사라지고, 다른 사람들의 일정은 그대로 남아요.",
    ["Leave"] = "빠지기",
    ["|cffff5f5fLeave event|r"] = "|cffff5f5f일정에서 빠지기|r",
    ["Note deleted."] = "메모를 삭제했어요.",
    ["Note saved."] = "메모를 저장했어요.",
    ["Off"] = "끔",
    ["Open an event first."] = "먼저 일정을 열어 주세요.",
    ["Open in Blizzard calendar"] = "기본 달력에서 열기",
    ["Open preset manager"] = "프리셋 관리 열기",
    ["Open the details of the event to copy first."] = "먼저 복사할 일정의 세부 창을 열어 주세요.",
    ["Open the details of the event to delete first."] = "삭제할 일정의 세부 창을 먼저 열어 주세요.",
    ["Open the details of the event to edit first."] = "먼저 수정할 일정의 세부 창을 열어 주세요.",
    ["Open the details of the event to lock first."] = "잠글 일정의 세부 창을 먼저 열어 주세요.",
    ["Other"] = "기타",
    ["Out"] = "불참",
    ["Out (counts as declined)"] = "불참 (거절 처리)",
    ["Pick a location (difficulty) from the raid/dungeon list."] = "공격대/던전 목록에서 장소(난이도)를 눌러 골라 주세요.",
    ["Pick a preset on the left or create a new one first."] = "먼저 왼쪽에서 프리셋을 고르거나 새로 만드세요.",
    ["Pick a raid and difficulty from the list first."] = "목록에서 레이드와 난이도를 먼저 골라 주세요.",
    ["Preview difficulty: "] = "미리보기 난이도: ",
    ["Purple"] = "보라",
    ["Raid"] = "공격대",
    ["Raid / dungeon (click one in the list)"] = "공격대 / 던전 (목록에서 눌러 고르세요)",
    ["Raid mismatch · location %s / title %s"] = "레이드가 달라요 · 장소 %s / 제목 %s",
    ["Raid presets"] = "공대 프리셋",
    ["Raid warning"] = "레이드 경고",
    ["Ready check"] = "준비 확인",
    ["Red"] = "빨강",
    ["Reload"] = "다시 불러오기",
    ["Remove moderator"] = "관리자 해제",
    ["Repeat unanswered-event alerts (every N minutes, 0 = off)"] = "응답하지 않은 일정 반복 알림 (N분마다, 0이면 사용 안 함)",
    ["Repeat weekly:"] = "매주 복사:",
    ["Reset to defaults"] = "기본값으로 초기화",
    ["Resuming: %d week(s) left to copy."] = "남은 %d주를 이어서 복사해요.",
    ["Right-click: refresh"] = "오른쪽 클릭: 새로고침",
    ["Roster saves: |cff4ee88aAccepted + Tentative|r"] = "명단 저장 인원: |cff4ee88a수락 + 미정|r",
    ["Roster saves: |cffffd100Accepted only|r"] = "명단 저장 인원: |cffffd100수락만|r",
    ["Sat"] = "토",
    ["Save"] = "저장",
    ["Edit"] = "수정",
    ["Open the details of the event to edit first."] = "수정할 일정의 세부 창을 먼저 열어 주세요.",
    ["Couldn't save the description. WoW may have blocked it. Edit it in the Blizzard calendar."] = "메모를 저장하지 못했어요. 와우가 막았을 수 있어요. 기본 달력에서 수정해 주세요.",
    ["Description saved. Everyone invited sees it."] = "달력 메모를 저장했어요. 초대된 사람 모두에게 보여요.",
    ["Save event template too: |cff4ee88aOn|r"] = "일정 틀도 저장: |cff4ee88a켬|r",
    ["Save event template too: |cffff6060Off|r"] = "일정 틀도 저장: |cffff6060끔|r",
    ["Save roster as preset"] = "이 명단을 프리셋으로",
    ["Save this basis"] = "이 기준으로 저장",
    ["Save this event's %s roster as a preset.\nPreset name (an existing preset with the same name is replaced):"] = "이 일정의 %s 명단을 프리셋으로 저장해요.\n프리셋 이름 (같은 이름이 있으면 명단을 바꿔요):",
    ["Saved preset '%s'. %s"] = "프리셋 '%s' 를 저장했어요. %s",
    ["Scale "] = "배율 ",
    ["Selected day"] = "선택한 날",
    ["Set basis"] = "기준 지정",
    ["Settings"] = "설정",
    ["Settings reset to defaults."] = "설정을 기본값으로 되돌렸어요.",
    ["Shift+right-click: settings"] = "Shift+오른쪽 클릭: 설정",
    ["Signed up"] = "신청",
    ["Split main/bench: |cff4ee88aOn|r"] = "주전/후보 나누기: |cff4ee88a켬|r",
    ["Split main/bench: |cffff6060Off|r"] = "주전/후보 나누기: |cffff6060끔|r",
    ["Standby"] = "대기",
    ["Starting soon (in "] = "일정 시작 임박 (",
    ["Starting soon (in 50m)"] = "일정 시작 임박 (50분 후)",
    ["Status: "] = "상태: ",
    ["Sun"] = "일",
    ["Synced characters: %d\nLog data: %s"] = "동기화된 캐릭터 %d명\n로그 데이터: %s",
    ["Tank"] = "탱",
    ["Target %d (%s)  Accepted %d  %s"] = "목표 %d명 (%s)  수락 %d명  %s",
    ["Teal"] = "청록",
    ["Template: %s%s%s"] = "일정 틀: %s%s%s",
    ["Tentative"] = "미정",
    ["Tentative (gray)"] = "미정(회색)",
    ["Tentative / unknown difficulty"] = "미정 / 난이도 미확정",
    ["Test alert"] = "알림 테스트",
    ["Test alert ("] = "알림 테스트 (",
    ["The language changes after reloading the UI. Reload now?"] = "언어는 UI를 다시 불러온 뒤 바뀌어요. 지금 다시 불러올까요?",
    ["The saved font couldn't be loaded, so the default font is back: "] = "저장된 글꼴을 불러올 수 없어 기본 글꼴로 되돌렸어요: ",
    ["The server doesn't seem to have your response yet. Check the status in the game calendar."] = "응답이 서버에 아직 반영되지 않은 것 같아요. 인게임 달력에서 상태를 확인해 주세요.",
    ["Thu"] = "목",
    ["Time (24h, hour : minute)"] = "시간 (24시간제, 시 : 분)",
    ["Title"] = "제목",
    ["To edit, the event's detail window must be open."] = "수정하려면 일정 세부 창을 열어 둔 상태여야 해요.",
    ["To invite, that event's detail window must be open."] = "초대하려면 그 일정의 세부 창을 열어 둔 상태여야 해요.",
    ["Today"] = "오늘",
    ["Tue"] = "화",
    ["Type"] = "종류",
    ["UI font"] = "전체 UI 글꼴",
    ["UI scale"] = "UI 크기 (배율)",
    ["Unanswered event"] = "응답하지 않은 일정",
    ["Unanswered: "] = "응답하지 않은 일정 ",
    ["Unknown difficulty (gray)"] = "난이도 미확정(회색)",
    ["Unlock"] = "잠금 해제",
    ["Upcoming"] = "다가오는 일정",
    ["Usage: /wcal alert lead 60 10  (alert N minutes before start)"] = "사용법: /wcal alert lead 60 10  (시작 N분 전에 알림)",
    ["Usage: /wcal scale 1.2  (0.6 - 2.0)"] = "사용법: /wcal scale 1.2  (0.6 ~ 2.0)",
    ["Warband Calendar"] = "전투부대 달력",
    ["Invite accepted players to group (%d)"] = "수락한 사람 공격대 초대 (%d명)",
    ["Can't send group invites during combat."] = "전투 중에는 공격대 초대를 보낼 수 없어요.",
    ["Only the event's creator or a moderator can do this."] = "일정을 만든 사람이나 관리자만 쓸 수 있어요.",
    ["Only the group leader or an assistant can invite."] = "파티장이나 부공격대장만 초대할 수 있어요.",
    ["Everyone who accepted is already in your group."] = "수락한 사람이 모두 이미 그룹에 있어요.",
    ["Inviting %d accepted player(s) to the group..."] = "수락한 %d명을 그룹에 초대해요...",
    ["Combat started, so group invites stopped. Press the button again afterwards."] = "전투가 시작돼서 초대를 멈췄어요. 전투가 끝나면 버튼을 다시 눌러 주세요.",
    ["Group invites sent: %d."] = "그룹 초대를 %d명에게 보냈어요.",
    ["Nobody has joined yet, so the party can't become a raid. Press the button again once someone joins."] = "아직 아무도 들어오지 않아서 공격대로 바꾸지 못했어요. 누군가 들어온 뒤 버튼을 다시 눌러 주세요.",
    ["Game calendar: |cff4ee88aWarband|r"] = "게임 달력 버튼: |cff4ee88a이 애드온|r",
    ["Game calendar: |cffff6060Blizzard|r"] = "게임 달력 버튼: |cffff6060기본 달력|r",
    ["Warband Calendar settings"] = "전투부대 달력 설정",
    ["Blizzard calendar"] = "기본 달력으로",
    ["Switch to the Blizzard calendar"] = "기본 달력으로 바꾸기",
    ["The game's calendar button will open the Blizzard calendar. Switch back with the Warband Calendar button above it."] = "게임의 달력 버튼을 누르면 기본 달력이 열려요. 기본 달력 위의 '전투부대 달력' 버튼으로 다시 돌아올 수 있어요.",
    ["The game's calendar button now opens the Blizzard calendar. Use |cffffd100Warband Calendar|r above it to switch back."] = "이제 게임의 달력 버튼은 기본 달력을 열어요. 기본 달력 위의 |cffffd100전투부대 달력|r 버튼으로 돌아올 수 있어요.",
    ["Wed"] = "수",
    ["Weekly copy finished: %d week(s) created"] = "매주 복사를 마쳤어요: %d주 성공",
    ["Weekly copy: week %d/%d..."] = "매주 복사 %d/%d주차...",
    ["Whisper"] = "귓속말",
    ["With main/bench split you can invite 'main only' or 'everyone'.|r"] = "주전/후보를 나누면 '주전만 / 전원' 을 골라 초대할 수 있어요.|r",
    ["Your events overlap"] = "응답한 일정이 겹쳐요",
    ["accepted + tentative"] = "수락·미정",
    ["d"] = "일 후",
    [" (%+d day)"] = " (%+d일)",
    ["(realm) · your time "] = "(서버) · 내 시간 ",
    ["h"] = "시간 후",
    ["some %s scores"] = "일부 %s 점수",
    ["weeks"] = "주",
    ["|cff66ccffNote|r"] = "|cff66ccff메모|r",
    ["|cff4ee88aEvery class is covered|r"] = "|cff4ee88a모든 직업 있어요|r",
    ["|cff4ee88aFull|r"] = "|cff4ee88a인원 충족|r",
    ["|cff4ee88aIn progress|r"] = "|cff4ee88a진행 중|r",
    ["|cff777777(No description)|r"] = "|cff777777(작성된 메모가 없어요)|r",
    ["|cff777777(No description, or not saved yet. Open the event once to save it.)|r"] = "|cff777777(작성된 메모가 없거나 아직 저장되지 않았어요. 일정을 한 번 열어 보면 저장돼요)|r",
    ["|cff777777Average by role: log data needed|r"] = "|cff777777역할별 평균: 로그 데이터 필요|r",
    ["|cff999999(Nothing matches. Try another difficulty filter or toggle 'Current expansion only'.)|r"] = "|cff999999(조건에 맞는 장소가 없어요. 난이도 필터나 '현재 확장팩만 보기'를 바꿔 보세요)|r",
    ["|cff999999Last synced "] = "|cff999999마지막 동기화 ",
    ["|cff999999Log basis: download score data first|r"] = "|cff999999로그 기준: 점수 데이터를 먼저 받아 오세요|r",
    ["|cff999999No log data (WarbandCalendarData.lua)|r"] = "|cff999999로그 데이터 없음 (WarbandCalendarData.lua)|r",
    ["|cff999999Not accepted|r"] = "|cff999999미수락|r",
    ["|cff999999Unknown difficulty, so the log average can't be calculated|r"] = "|cff999999난이도를 알 수 없어 로그 평균을 계산할 수 없어요|r",
    ["|cff999999Unknown raid|r"] = "|cff999999레이드 모름|r",
    ["|cff999999none|r"] = "|cff999999없음|r",
    ["|cff9a9aa8Create one with 'New preset' at the bottom left.|r"] = "|cff9a9aa8왼쪽 아래 '새 프리셋'으로 만들어 보세요.|r",
    ["|cff9a9aa8Event template = title, raid, difficulty, time, description. Picking a preset for a new event fills them in. "] = "|cff9a9aa8일정 틀 = 제목·레이드·난이도·시간·설명. 새 일정에서 프리셋을 고르면 같이 채워져요. ",
    ["|cff9a9aa8No events in this period|r"] = "|cff9a9aa8이 기간에 잡힌 일정이 없어요|r",
    ["|cff9a9aa8No saved presets|r"] = "|cff9a9aa8저장된 프리셋이 없어요|r",
    ["|cff9a9aa8No template (saving from an event's details includes one)|r"] = "|cff9a9aa8일정 틀 없음 (세부 창에서 저장하면 같이 들어가요)|r",
    ["|cff9a9aa8Press Enter to rename|r"] = "|cff9a9aa8엔터로 바꿔요|r",
    ["|cff9a9aa8You can also use 'Save roster as preset'|r\n|cff9a9aa8in an event's details.|r"] = "|cff9a9aa8일정 세부 창의 '이 명단을 프리셋으로'|r\n|cff9a9aa8로도 만들 수 있어요.|r",
    ["|cff9a9aa8▼ Scroll for more|r"] = "|cff9a9aa8▼ 휠로 더 보기|r",
    ["|cffb0b0b8Joined|r %d"] = "|cffb0b0b8공대 수락|r %d명",
    ["|cffb0b0b8Joined|r |cff%s%d/%d|r"] = "|cffb0b0b8공대 수락|r |cff%s%d/%d|r",
    ["|cffff5f5fDelete event|r"] = "|cffff5f5f일정 삭제|r",
    ["|cffff5f5fMissing classes ("] = "|cffff5f5f필요 직업 (",
    ["|cffff5f5fMissing classes %d|r"] = "|cffff5f5f없는 직업 %d|r",
    ["|cffffd100[-] Log details|r"] = "|cffffd100[-] 로그 자세히|r",
    ["|cffffd100[+] Log details|r"] = "|cffffd100[+] 로그 자세히|r",
    ["Nobody accepted yet"] = "아직 수락한 사람이 없어요",
    ["Unknown role"] = "역할 모름",
    ["%d accepted"] = "%d명 수락",
    [" · of %d"] = " · %d명 중",
    ["|cffc9cdd8avg|r"] = "|cffc9cdd8평균|r",
    ["|cffffd100Calendar display|r"] = "|cffffd100달력 표시|r",
    ["Festivals"] = "축제",
    ["Weekly events"] = "주간 이벤트",
    ["Raid schedule"] = "공격대 일정",
    ["PvP brawls, bonus events, timewalking"] = "PvP 난투, 보너스 이벤트, 시간여행",
    ["Raid opening day, raid reset days, your characters' lockouts ending"] = "공격대 개방일, 레이드 초기화, 내 캐릭터 귀속 만료",
    ["Darkmoon Faire and holidays"] = "다크문 축제와 명절 이벤트",
    ["Weeks since the current raid opened, above the calendar"] = "현재 공격대가 열린 지 몇 주차인지 달력 위에 표시",
    ["PvP brawls"] = "PvP 난투",
    ["Bonus events / Timewalking"] = "보너스 이벤트·시간여행",
    ["Raid lockouts"] = "공격대 귀속",
    ["Raid reset days"] = "레이드 초기화",
    ["|cff4ee88aShow|r"] = "|cff4ee88a표시|r",
    ["|cffff6060Hide|r"] = "|cffff6060숨김|r",
    ["Raid reset"] = "레이드 초기화",
    ["Simple ribbons"] = "단순한 띠",
    ["Show the game's entries only as thin color lines. Their names stay in the day list and when you hover a day."] = "기본 달력 항목을 이름 없이 얇은 색 선으로만 보여 줘요. 이름은 오른쪽 목록과 날짜에 마우스를 올리면 나와요.",
    ["|cff4ee88aOn|r"] = "|cff4ee88a켜짐|r",
    ["|cffff6060Off|r"] = "|cffff6060꺼짐|r",
    ["Lockouts end (%d)"] = "귀속 만료 (%d)",
    ["The Venomous Abyss"] = "맹독 심연",
    ["%s opens"] = "%s 개방",
    ["Raid opening day"] = "공격대 개방일",
    ["Raid week counter"] = "공격대 주차 표시",
    ["|cffffffffWeek %d|r  ·  day %d"] = "|cffffffff%d주차|r  ·  %d일째",
    ["opens in %d days"] = "개방까지 %d일",
    ["WoW festivals on the calendar: |cff4ee88aShow|r"] = "달력에 와우 축제: |cff4ee88a표시|r",
    ["WoW festivals on the calendar: |cffff6060Hide|r"] = "달력에 와우 축제: |cffff6060숨김|r",
    ["Log details in event window: |cff4ee88aOpen|r"] = "세부 창 로그 자세히: |cff4ee88a펼침|r",
    ["Log details in event window: |cffffd100Folded|r"] = "세부 창 로그 자세히: |cffffd100접힘|r",
    ["Accepted %d"] = "수락 %d명",
    ["|cffff5f5fRemove invite|r"] = "|cffff5f5f초대 취소|r",
    ["|cffff5f5fShort "] = "|cffff5f5f부족 ",
    ["|cffff6060Delete|r"] = "|cffff6060삭제|r",
    ["|cffff6060Remove from roster|r"] = "|cffff6060명단에서 빼기|r",
    ["|cffff8000Mythic|r  |cffa335eeHeroic|r  |cff0070ddNormal|r  (background)\n"] = "|cffff8000신화|r  |cffa335ee영웅|r  |cff0070dd일반|r  (배경)\n",
    ["|cffff9f1aOver "] = "|cffff9f1a초과 ",
    ["|cffff9f1aOverlap|r"] = "|cffff9f1a겹침|r",
    ["|cffff9f1aSaved snapshot.|r Log in on that character to respond or manage:"] = "|cffff9f1a저장된 정보예요.|r 응답/관리는 해당 캐릭터로 접속해야 해요:",
    ["|cffff9f1aWarning|r  There is already an event at %s:\n%s\n\nSave anyway?"] = "|cffff9f1a경고|r  %s 에 이미 다른 일정이 있어요:\n%s\n\n그래도 저장할까요?",
    ["|cffff9f1a[Overlap]|r |cffffcc88"] = "|cffff9f1a[겹침]|r |cffffcc88같은 시간에 일정이 ",
    ["|cffffd100Alert style (preview)|r"] = "|cffffd100알림 모양 (미리보기)|r",
    ["|cffffd100Alerts|r"] = "|cffffd100알림|r",
    ["|cffffd100Avg log|r"] = "|cffffd100평균 로그|r",
    ["|cffffd100Display|r"] = "|cffffd100화면|r",
    ["|cffffd100Event description|r"] = "|cffffd100달력 메모|r",
    ["|cffffd100Locked|r"] = "|cffffd100잠김|r",
    ["|cffffd100Manage presets…|r"] = "|cffffd100프리셋 관리…|r",
    ["|cffffd100Manual basis now: "] = "|cffffd100지금 수동 지정: ",
    ["|cffffd100Members|r  |cff9a9aa8(click: role · main/bench · remove)|r"] = "|cffffd100공대원|r  |cff9a9aa8(누르면 역할·주전/후보·빼기)|r",
    ["|cffffd100My private note|r"] = "|cffffd100내 개인 메모|r",
    ["|cffffd100Name|r"] = "|cffffd100닉네임|r",
    ["|cffffd100Presets|r"] = "|cffffd100프리셋|r",
    ["|cffffd100Raid presets|r"] = "|cffffd100공대 프리셋|r",
    ["|cffffd100Status|r"] = "|cffffd100상태|r",
    ["|cffffd100Which raid and difficulty should this event's log scores use?|r"] = "|cffffd100이 일정의 로그 점수를 어느 레이드·난이도로 볼까요?|r",
    ["|cffffd100[Locked]|r |cffddddddResponses can't be changed|r"] = "|cffffd100[잠김]|r |cffdddddd응답을 바꿀 수 없어요|r",
    ["|r"] = "명|r",
    ["※ Creates a new event on this character. Past times aren't allowed. Its details open and invites go out automatically."] = "※ 지금 접속한 캐릭터로 새 일정을 만들어요. 과거 시간은 만들 수 없어요. 만든 뒤 자동으로 세부 창이 열리고 초대를 보내요.",
    ["※ Editing an existing event. Invitees will see the changes. After saving you return to its details."] = "※ 이미 만들어진 일정을 고쳐요. 초대받은 사람들에게도 변경이 반영돼요. 저장하면 이 일정의 세부 창으로 다시 돌아와요.",
}
local function T(s)
    if LANG == "ko" then return KO[s] or s end
    return s
end
local MONTHS = { "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December" }
local function FmtMonth(y, m)
    if LANG == "ko" then return string.format("%d년 %d월", y, m) end
    return (MONTHS[m] or tostring(m)) .. " " .. y
end

local function Main()
local DB -- WarbandCalendarDB after ADDON_LOADED (account-wide storage)

---------------------------------------------------------------------
-- Layout / theme (size can also be scaled, e.g. /wcal scale 1.2)
---------------------------------------------------------------------
local CELL_W, CELL_H = 108, 92
local GRID_X, GRID_Y = 16, -112
local PANEL_X = GRID_X + 7 * CELL_W + 14
local PANEL_W = 250
local SLOT_H = 34
local FRAME_W = PANEL_X + PANEL_W + 18
local FRAME_H = -GRID_Y + 6 * CELL_H + 22
local FONT = STANDARD_TEXT_FONT -- changeable in settings
local FSIZE = 0                  -- font size offset (settings)
local FONT_REG = {}              -- font strings to re-apply the font to
local WHITE = "Interface\\Buttons\\WHITE8X8"
local WEEKDAYS = { T("Sun"), T("Mon"), T("Tue"), T("Wed"), T("Thu"), T("Fri"), T("Sat") }

-- Text: outline + shadow so it stays crisp on dark backgrounds
local function RegFont(fs, size, flags)
    if fs then FONT_REG[#FONT_REG + 1] = { fs = fs, size = size, flags = flags or "" } end
end

local function FS(parent, size, justify, flags)
    local fs = parent:CreateFontString(nil, "OVERLAY")
    fs:SetFont(FONT, size + FSIZE, flags or "OUTLINE")
    fs:SetJustifyH(justify or "LEFT")
    fs:SetShadowColor(0, 0, 0, 1)
    fs:SetShadowOffset(1, -1)
    local rec = { fs = fs, size = size, flags = flags or "OUTLINE" }
    FONT_REG[#FONT_REG + 1] = rec
    fs._reg = rec
    return fs
end

-- Change size/outline while keeping the font settings (font / size offset)
local function SetFS(fs, size, flags)
    if fs._reg then fs._reg.size, fs._reg.flags = size, flags end
    fs:SetFont(FONT, size + FSIZE, flags)
end

-- Calendar-shaped icon: colored band on top + day number (used by the minimap button and alerts)
local function MakeCalIcon(parent, size)
    local c = CreateFrame("Frame", nil, parent)
    c:SetSize(size, size)
    c.shadow = c:CreateTexture(nil, "BACKGROUND")
    c.shadow:SetAllPoints(); c.shadow:SetColorTexture(0, 0, 0, 0.55)
    c.body = c:CreateTexture(nil, "BORDER")
    c.body:SetPoint("TOPLEFT", 1, -1); c.body:SetPoint("BOTTOMRIGHT", -1, 1)
    c.body:SetColorTexture(0.96, 0.96, 0.98, 1)
    c.head = c:CreateTexture(nil, "ARTWORK")
    c.head:SetPoint("TOPLEFT", 1, -1); c.head:SetPoint("TOPRIGHT", -1, -1)
    c.head:SetHeight(math.max(4, math.floor(size * 0.30)))
    c.head:SetColorTexture(0.86, 0.22, 0.22, 1)
    c.num = FS(c, math.max(10, math.floor(size * 0.46)), "CENTER", "")
    c.num:SetPoint("CENTER", c, "CENTER", 0, -math.floor(size * 0.12))
    c.num:SetTextColor(0.08, 0.08, 0.14)
    c.num:SetShadowColor(0, 0, 0, 0)
    function c:SetDay(n) self.num:SetText(n and tostring(n) or "") end
    function c:SetHead(r, g, b) self.head:SetColorTexture(r, g, b, 1) end
    return c
end

-- Scrollable pick list. lb:SetItems({ {text=, value=}, ... }, selectedValue), lb.onSelect(value)
local function MakeListBox(parent, w, rows, rowH)
    local lb = CreateFrame("Frame", nil, parent)
    lb:SetSize(w, rows * rowH + 4)
    local bg = lb:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints(); bg:SetColorTexture(1, 1, 1, 0.07)
    local sf = CreateFrame("ScrollFrame", nil, lb, "UIPanelScrollFrameTemplate")
    sf:SetPoint("TOPLEFT", 2, -2); sf:SetPoint("BOTTOMRIGHT", -24, 2)
    lb.content = CreateFrame("Frame", nil, sf)
    lb.content:SetSize(w - 30, 10)
    sf:SetScrollChild(lb.content)
    lb.rows = {}
    function lb:SetItems(items, selected)
        self.content:SetHeight(math.max(#items * rowH, 1))
        for i, it in ipairs(items) do
            local r = self.rows[i]
            if not r then
                r = CreateFrame("Button", nil, self.content)
                r:SetSize(w - 30, rowH)
                r:SetPoint("TOPLEFT", self.content, "TOPLEFT", 0, -(i - 1) * rowH)
                r.sel = r:CreateTexture(nil, "BACKGROUND")
                r.sel:SetAllPoints(); r.sel:SetColorTexture(1, 0.82, 0, 0.30)
                r:SetHighlightTexture(WHITE); r:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.15)
                r.text = FS(r, 13, "LEFT")
                r.text:SetPoint("LEFT", 8, 0); r.text:SetWidth(w - 50); r.text:SetWordWrap(false)
                r:SetScript("OnClick", function(btn) if lb.onSelect then lb.onSelect(btn.value) end end)
                self.rows[i] = r
            end
            r.value = it.value
            r.text:SetText(it.text)
            r.sel:SetShown(it.value == selected)
            r:Show()
        end
        for i = #items + 1, #self.rows do self.rows[i]:Hide() end
    end
    return lb
end

-- Only show invitable events (skip holidays, raid resets/lockouts and other built-in events)
local ALLOWED = { PLAYER = true, GUILD_EVENT = true, COMMUNITY_EVENT = true }

-- 0 invited, 1 accepted, 2 declined, 3 confirmed, 4 out, 5 standby, 6 signed up, 7 not signed up, 8 tentative
local STATUS = { [0] = T("Invited"), T("Accepted"), T("Declined"), T("Confirmed"), T("Out"), T("Standby"), T("Signed up"), T("Not signed up"), T("Tentative") }

-- accepted = green, declined = red, tentative = orange, no reply = gray
-- bright, saturated response colors (same values as the PC program and mobile page)
local KIND_HEX = { accept = "4ee88a", decline = "ff5f5f", tentative = "ffab40", pending = "cfd3dc" }
-- accepted if any of my characters accepted, else tentative, else no reply if a character still has to answer; declined only if all declined
local KIND_RANK = { decline = 0, pending = 1, tentative = 2, accept = 3 }
local function Kind(s)
    if s == 1 or s == 3 or s == 6 then return "accept" end
    if s == 2 or s == 4 then return "decline" end
    if s == 8 or s == 5 then return "tentative" end
    return "pending"
end
local function Paint(text, kind) return "|cff" .. KIND_HEX[kind] .. text .. "|r" end

-- Difficulty of an event's title/location → item quality color
local NEUTRAL = { 0.35, 0.35, 0.42 }
local DIFFICULTY = {
    { name = T("Mythic"), keys = { "신화", "mythic" }, color = { 1.00, 0.50, 0.00 }, wcl = 5, size = 20 }, -- legendary
    { name = T("Heroic"), keys = { "영웅", "heroic" }, color = { 0.64, 0.21, 0.93 }, wcl = 4, size = 30 }, -- epic
    { name = T("Normal"), keys = { "일반", "normal" }, color = { 0.00, 0.44, 0.87 }, wcl = 3, size = 30 }, -- rare
}
-- raid/dungeon difficulty ID → DIFFICULTY index (1 mythic, 2 heroic, 3 normal)
local DIFF_BY_ID = { [16] = 1, [23] = 1, [8] = 1, [15] = 2, [2] = 2, [14] = 3, [1] = 3 }
local TYPE_NAMES = { [0] = T("Raid"), [1] = T("Dungeon"), [2] = "PvP", [3] = T("Meeting"), [4] = T("Other") }
local ROLE_NAMES = { T = T("Tank"), H = T("Healer"), D = T("DPS") }
-- role colors: tank = blue, healer = green, dps = red
local ROLE_HEX = { T = "4da6ff", H = "4dff6e", D = "ff5555" }
local function RoleText(code)
    if not ROLE_NAMES[code] then return "" end
    return "|cff" .. ROLE_HEX[code] .. ROLE_NAMES[code] .. "|r"
end
-- a raid should have at least one of every class (13 retail classes)
local ALL_CLASSES = { "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST", "DEATHKNIGHT", "SHAMAN",
    "MAGE", "WARLOCK", "MONK", "DRUID", "DEMONHUNTER", "EVOKER" }

---------------------------------------------------------------------
-- Utilities
---------------------------------------------------------------------
local function DiffIndexByText(text)
    local t = string.lower(text or "")
    for i, d in ipairs(DIFFICULTY) do
        for _, k in ipairs(d.keys) do
            if string.find(t, k, 1, true) then return i end
        end
    end
end

-- 1st: difficulty ID of the event's raid/dungeon, 2nd: text such as 'Raid Name (Mythic)', 3rd: the event title
local function DiffIndex(meta, title)
    if meta then
        local idx = meta.diffId and DIFF_BY_ID[meta.diffId]
        if idx then return idx end
        idx = DiffIndexByText(meta.label)
        if idx then return idx end
    end
    return DiffIndexByText(title)
end

-- helpers for the log score basis (raid + difficulty)
local LG = {}
-- raid presets (filled in the 'Presets' section below)
local PR = {}

-- 'Raid Name (Mythic)' → 'Raid Name'
function LG.RaidBase(label)
    local s = string.gsub(label or "", "%b()", "")
    return (string.gsub(s, "^%s*(.-)%s*$", "%1"))
end

-- manual 'log basis' for when the raid leader's title and raid location disagree
-- DB.logOv[eventKey] = { label = "Raid Name (Mythic)", diffId = 16 }
function LG.Ov(key)
    return (DB and key) and DB.logOv[key] or nil
end

-- difficulty index, and whether it came from a manual basis
function LG.Diff(key, meta, title)
    local ov = LG.Ov(key)
    if ov then
        local idx = (ov.diffId and DIFF_BY_ID[ov.diffId]) or DiffIndexByText(ov.label)
        if idx then return idx, true end
    end
    return DiffIndex(meta, title), false
end

-- returns (location's, title's) when location and title point to different difficulties
function LG.DiffConflict(meta, title)
    local a = meta and ((meta.diffId and DIFF_BY_ID[meta.diffId]) or DiffIndexByText(meta.label))
    local b = DiffIndexByText(title)
    if a and b and a ~= b then return a, b end
end

local function DiffColor(ev)
    local idx = LG.Diff(ev.key, DB and ev.key and DB.info[ev.key], ev.title)
    return idx and DIFFICULTY[idx].color or nil
end

local function Byte(x) return math.floor(x * 255 + 0.5) end

local function ColoredName(name, class)
    local c = class and RAID_CLASS_COLORS and RAID_CLASS_COLORS[class]
    if not c then return name or "?" end
    return string.format("|cff%02x%02x%02x%s|r", Byte(c.r), Byte(c.g), Byte(c.b), name or "?")
end

local function DateKey(y, m, d) return string.format("%04d-%02d-%02d", y, m, d) end

-- Event key: date|time|title (+ |#ID when there is an event ID). Events with the same day, time and title are told apart by ID.
local function EventKey(dateKey, hour, minute, title, id)
    local k = string.format("%s|%02d:%02d|%s", dateKey, hour, minute, title or "")
    if id then k = k .. "|#" .. id end
    return k
end
local function BaseKey(key) return (string.gsub(key or "", "|#%d+$", "")) end
-- So data saved without an ID still reads: fall back to the plain key when the ID key is missing
local FALLBACK_MT = { __index = function(t, k)
    if type(k) == "string" then
        local b = string.gsub(k, "|#%d+$", "")
        if b ~= k then return rawget(t, b) end
    end
end }

-- Names without a realm get the current character's realm, so everything is 'Name-Realm'
local function FullName(name)
    if not name then return nil end
    if string.find(name, "-", 1, true) then return name end
    local realm = (GetNormalizedRealmName and GetNormalizedRealmName()) or GetRealmName() or ""
    return name .. "-" .. realm
end

local function MyKey() return (UnitName("player") or "?") .. "-" .. (GetRealmName() or "?") end

-- Log score colors (Warcraft Logs palette)
local function ParseHex(v)
    if v >= 100 then return "e5cc80" end
    if v >= 99 then return "e268a8" end
    if v >= 95 then return "ff8000" end
    if v >= 75 then return "a335ee" end
    if v >= 50 then return "0070ff" end
    if v >= 25 then return "1eff00" end
    return "9d9d9d"
end
local function ParseText(v)
    if not v then return "|cff777777-|r" end
    return string.format("|cff%s%.1f|r", ParseHex(v), v)
end

local function Scores() return WarbandCalendarScores and WarbandCalendarScores.scores or nil end
-- raids with downloaded scores: { [zoneID] = "Raid Name" }
function LG.Zones() return WarbandCalendarScores and WarbandCalendarScores.zones or nil end
-- the raid with the most scores (used when showing another raid's scores instead)
function LG.MainZone() return WarbandCalendarScores and WarbandCalendarScores.main or nil end

-- find the zone ID for an event location name ('Raid Name (Mythic)')
function LG.ZoneId(label)
    local zs = LG.Zones()
    local base = string.lower(LG.RaidBase(label))
    if not zs or base == "" then return nil end
    for id, nm in pairs(zs) do
        local n = string.lower(nm or "")
        if n ~= "" and (n == base or string.find(base, n, 1, true) or string.find(n, base, 1, true)) then
            return id, nm
        end
    end
end

-- returns (location name, name in title) when the title names a different raid
function LG.RaidConflict(meta, title)
    local zs = LG.Zones()
    if not zs or not meta then return nil end
    local here = string.lower(LG.RaidBase(meta.label))
    local t = string.lower(title or "")
    if here == "" or t == "" then return nil end
    for _, nm in pairs(zs) do
        local n = string.lower(nm or "")
        if n ~= "" and string.find(t, n, 1, true) and not string.find(here, n, 1, true)
           and not string.find(n, here, 1, true) then
            return LG.RaidBase(meta.label), nm
        end
    end
end

-- pick one score for a player → score, zone ID used, whether another raid stood in
function LG.Score(sc, wd, zoneId)
    if not sc or not wd then return nil end
    local z = sc.z
    if not z then return sc[wd], nil, false end -- old format without per-raid scores
    if zoneId and z[zoneId] and z[zoneId][wd] then return z[zoneId][wd], zoneId, false end
    local main = LG.MainZone()
    if main and z[main] and z[main][wd] then return z[main][wd], main, true end
    local bid, be
    for id, byDiff in pairs(z) do
        local e = byDiff[wd]
        if e and (not be or (e.b or 0) > (be.b or 0)) then bid, be = id, e end
    end
    if be then return be, bid, true end
end

local function Say(msg) print("|cffffd100[" .. T("Warband Calendar") .. "]|r " .. msg) end

local SetMemo -- forward declaration (shared by the right panel and the detail window)
local ToggleSettings -- forward declaration (defined in 'Settings window' below)
local CheckReminders -- forward declaration (defined in 'Alerts' below)
local QueueEvent -- forward declaration (defined in 'Background fill-in' below)
local PENDING = {} -- a response just clicked (kept on screen until the server has it): [eventKey] = { status, expires }

---------------------------------------------------------------------
-- Data: snapshot the logged-in character's calendar into account-wide storage
---------------------------------------------------------------------
local function SnapshotMonth(char, offset, isMe)
    local mi = C_Calendar.GetMonthInfo(offset)
    if not mi then return end

    local total, found, hol, lock = 0, {}, {}, {}
    for day = 1, mi.numDays do
        local n = C_Calendar.GetNumDayEvents(offset, day)
        total = total + n
        for i = 1, n do
            local ev = C_Calendar.GetDayEvent(offset, day, i)
            local ct = ev and ev.calendarType
            if (ct == "HOLIDAY" or ct == "RAID_RESET") and ev.title and ev.title ~= "" then
                -- the game's own entries (same for every character): festivals, PvP brawls, bonus events, raid resets.
                -- Kept apart from invites and drawn as ribbons when turned on in Settings → Calendar display
                hol[day] = hol[day] or {}
                local dup
                for _, h in ipairs(hol[day]) do if h.t == ev.title and (h.r and true) == (ct == "RAID_RESET") then dup = true end end
                -- s = START / ONGOING / END (multi-day entries run across the days)
                if not dup then tinsert(hol[day], { t = ev.title, s = ev.sequenceType, r = (ct == "RAID_RESET") or nil }) end
            elseif ct == "RAID_LOCKOUT" and ev.title then
                -- this character's raid lockout ends that day
                lock[day] = lock[day] or {}
                tinsert(lock[day], { t = ev.title, d = ev.difficultyName })
            end
            if ev and ALLOWED[ev.calendarType] and ev.startTime then
                local title = ev.title or ""
                local status = ev.inviteStatus
                local key = EventKey(DateKey(mi.year, mi.month, day), ev.startTime.hour, ev.startTime.minute, title, ev.eventID)
                local p = PENDING[key]
                if p then -- if we just responded but still read the old status, keep showing the new one
                    if status == p.status or GetTime() > p.expires then PENDING[key] = nil else status = p.status end
                end
                found[day] = found[day] or {}
                tinsert(found[day], {
                    title = title,
                    hour = ev.startTime.hour, minute = ev.startTime.minute,
                    status = status, ctype = ev.calendarType, locked = ev.isLocked and true or nil, id = ev.eventID,
                })
                if ev.eventType == 0 or ev.eventType == 1 then -- raid, dungeon
                    QueueEvent(offset, day, i, key)
                end
            end
        end
    end
    -- 0 events including built-in ones (holidays etc.) means the month hasn't loaded → don't overwrite
    if total == 0 then return end
    for day = 1, mi.numDays do
        char.events[DateKey(mi.year, mi.month, day)] = found[day]
        if DB.holidays then DB.holidays[DateKey(mi.year, mi.month, day)] = hol[day] end
        char.lockouts = char.lockouts or {}
        char.lockouts[DateKey(mi.year, mi.month, day)] = lock[day]
    end
end

local function Snapshot()
    if not DB then return end
    local name, realm = UnitName("player"), GetRealmName()
    if not name then return end
    local key = name .. "-" .. realm
    local char = DB.chars[key]
    if not char then
        char = { events = {} }
        DB.chars[key] = char
    end
    local _, classFile = UnitClass("player")
    char.name, char.class, char.updated = name, classFile, time()
    -- realm time zone as seconds from UTC, for the PC program / phone (f is created further down: call the API here)
    if C_DateAndTime.GetServerTimeLocal and GetServerTime then
        char.utcOff = math.floor((C_DateAndTime.GetServerTimeLocal() - GetServerTime()) / 900 + 0.5) * 900
    end
    DB.realmUtc = char.utcOff or DB.realmUtc

    for off = -1, 1 do SnapshotMonth(char, off) end

    local cutoff = date("%Y-%m-%d", time() - 45 * 86400)
    for k in pairs(char.events) do
        if k < cutoff then char.events[k] = nil end
    end
    for _, tbl in ipairs({ DB.info, DB.roster, DB.memos, DB.logOv }) do
        for k in pairs(tbl) do
            if string.sub(k, 1, 10) < cutoff then tbl[k] = nil end
        end
    end
end

-- Put one event of a day into the right group. Different event IDs are different events even with the same title and time
local function Group(list, byBase, dk, e, init)
    local eid = e.id
    if DB and DB.settings and DB.settings.mergeByTitle then eid = nil end -- /wcal merge: merge events with the same title + time
    local base = EventKey(dk, e.hour, e.minute, e.title)
    local groups = byBase[base]
    if not groups then groups = {}; byBase[base] = groups end
    local m2
    if eid then
        for _, g in ipairs(groups) do if g.id == eid then m2 = g; break end end
        if not m2 then for _, g in ipairs(groups) do if not g.id then m2 = g; break end end end -- merge with older saved data
        if m2 and not m2.id then m2.id = eid; m2.key = base .. "|#" .. eid end
    else
        if #groups == 1 then m2 = groups[1] else for _, g in ipairs(groups) do if not g.id then m2 = g; break end end end
    end
    if not m2 then
        m2 = init(base, eid)
        groups[#groups + 1] = m2
        list[#list + 1] = m2
    end
    return m2
end

-- overlap/duplicate marks: overlap = events at the same time, dupN/dupIdx = numbering when several share title and time
local function Annotate(list, timeKey)
    local byTime, byBase = {}, {}
    for _, ev in ipairs(list) do
        local tk = timeKey(ev)
        byTime[tk] = (byTime[tk] or 0) + 1
        byBase[ev.base] = byBase[ev.base] or {}
        tinsert(byBase[ev.base], ev)
    end
    for _, ev in ipairs(list) do
        local n = byTime[timeKey(ev)]
        ev.overlap = n > 1 and n or nil
        ev.dupN = #byBase[ev.base] > 1 and #byBase[ev.base] or nil
    end
    for _, g in pairs(byBase) do
        if #g > 1 then
            table.sort(g, function(x, y) return (x.id or 0) < (y.id or 0) end)
            for i, ev in ipairs(g) do ev.dupIdx = i end
        end
    end
end

-- one day's events: merge every character's snapshot
local function GetDay(y, m, d)
    local dk = DateKey(y, m, d)
    local byBase, list = {}, {}
    if not DB then return list end
    for ck, char in pairs(DB.chars) do
        local evs = char.events[dk]
        if evs then
            for _, e in ipairs(evs) do
                local m2 = Group(list, byBase, dk, e, function(base, id)
                    return { key = id and (base .. "|#" .. id) or base, base = base, id = id, title = e.title,
                             hour = e.hour, minute = e.minute, chars = {} }
                end)
                m2.chars[#m2.chars + 1] = { name = char.name or ck, class = char.class, status = e.status }
                if e.locked then m2.locked = true end
            end
        end
    end
    table.sort(list, function(a, b)
        if a.hour ~= b.hour then return a.hour < b.hour end
        if a.minute ~= b.minute then return a.minute < b.minute end
        if a.title ~= b.title then return a.title < b.title end
        return (a.id or 0) < (b.id or 0)
    end)
    for _, ev in ipairs(list) do
        table.sort(ev.chars, function(x, y) return x.name < y.name end)
    end
    Annotate(list, function(ev) return ev.hour * 60 + ev.minute end)
    return list
end

-- number events that share a title with #n
local function DispTitle(ev) return ev.title .. (ev.dupIdx and (" #" .. ev.dupIdx) or "") end

-- note about other events at the same time ("" if none)
local function OverlapText(y, m, d, hour, minute, key)
    local n = 0
    for _, e in ipairs(GetDay(y, m, d)) do
        if e.hour == hour and e.minute == minute and e.key ~= key then n = n + 1 end
    end
    if n == 0 then return "" end
    return T("|cffff9f1a[Overlap]|r |cffffcc88") .. n .. T(" more event(s) at the same time|r")
end

-- the most 'committed' response among my characters (accepted > tentative > declined > no reply)
local function MyKind(ev)
    local best = (#ev.chars > 0) and "decline" or "pending"
    for _, c in ipairs(ev.chars) do
        local k = Kind(c.status)
        if KIND_RANK[k] > KIND_RANK[best] then best = k end
    end
    return best
end

-- name of the accepted character (class color); first one + N when several
local function AcceptedLine(ev)
    local acc = {}
    for _, c in ipairs(ev.chars) do
        if Kind(c.status) == "accept" then acc[#acc + 1] = c end
    end
    if #acc == 0 then return T("|cff999999Not accepted|r") end
    local s = ColoredName(acc[1].name, acc[1].class)
    if #acc > 1 then s = s .. " +" .. (#acc - 1) end
    return s
end

-- for the panel: every character. accepted/tentative/declined in status color, names in class color
-- my characters, accepted first (accepted → tentative → no reply → declined; ties keep their order)
local CHAR_ORDER = { accept = 1, tentative = 2, pending = 3, decline = 4 }
local function AllCharsLine(ev)
    local parts, sorted = {}, {}
    for i, c in ipairs(ev.chars) do sorted[i] = { c = c, i = i } end
    table.sort(sorted, function(a, b)
        local ra, rb = CHAR_ORDER[Kind(a.c.status)] or 5, CHAR_ORDER[Kind(b.c.status)] or 5
        if ra ~= rb then return ra < rb end
        return a.i < b.i
    end)
    for _, e in ipairs(sorted) do
        local c = e.c
        local k = Kind(c.status)
        if k == "pending" then
            parts[#parts + 1] = string.format("|cff999999%s(%s)|r", c.name, STATUS[c.status] or "?")
        else
            parts[#parts + 1] = ColoredName(c.name, c.class) .. Paint("(" .. (STATUS[c.status] or "?") .. ")", k)
        end
    end
    return table.concat(parts, " ")
end

-- number of accepted (accepted/confirmed/signed up) players in the roster
local function AcceptedCount(key)
    local r = DB and DB.roster[key]
    if not r then return nil end
    local n = 0
    for _, p in ipairs(r.list) do
        if Kind(p.s) == "accept" then n = n + 1 end
    end
    return n
end

-- target size by difficulty (mythic 20, heroic/normal 30). nil for non-raid events
local function TargetSize(ev)
    local idx = DB and LG.Diff(ev.key, DB.info[ev.key], ev.title)
    return idx and DIFFICULTY[idx].size or nil
end

---------------------------------------------------------------------
-- Main frame
---------------------------------------------------------------------
local f = CreateFrame("Frame", "WarbandCalendarFrame", UIParent, "BasicFrameTemplateWithInset")
-- time zones: calendar times are REALM time, time() is THIS PC's clock (they differ outside Korea).
-- f.RealmOffset(): the realm's wall clock minus this PC's wall clock, in seconds, rounded to 15 minutes.
-- A realm time t (as time({...})) happens at the real moment t - f.RealmOffset().
function f.RealmOffset()
    local c = C_DateAndTime.GetCurrentCalendarTime()
    if not (c and c.year and GetServerTime) then return 0 end
    local asLocal = time({ year = c.year, month = c.month, day = c.monthDay, hour = c.hour, min = c.minute, sec = 0 })
    return math.floor((asLocal - GetServerTime()) / 900 + 0.5) * 900
end
-- the realm's time zone as seconds from UTC (saved for the PC program and the phone page)
function f.RealmUtcOffset()
    if not (C_DateAndTime.GetServerTimeLocal and GetServerTime) then return nil end
    return math.floor((C_DateAndTime.GetServerTimeLocal() - GetServerTime()) / 900 + 0.5) * 900
end
-- a realm time shown in this PC's time ("13:00", "01:00 +1d"); nil when both clocks agree
function f.LocalTimeText(y, mo, d, h, mi)
    local off = f.RealmOffset()
    if off == 0 or not y then return nil end
    local lt = date("*t", time({ year = y, month = mo, day = d, hour = h, min = mi, sec = 0 }) - off)
    local dd = math.floor((time({ year = lt.year, month = lt.month, day = lt.day, hour = 12 })
        - time({ year = y, month = mo, day = d, hour = 12 })) / 86400 + 0.5)
    return string.format("%02d:%02d", lt.hour, lt.min) .. (dd ~= 0 and string.format(T(" (%+d day)"), dd) or "")
end
-- the game's own calendar entries, drawn as ribbons (Settings → Calendar display, all off by default)
--   fest = festivals, brawl = PvP brawls, weekly = bonus events / timewalking, lock = raid lockouts end, reset = raid reset
f.HOL_COLORS = { { 0.36, 0.78, 1.00 }, { 1.00, 0.52, 0.76 }, { 0.66, 0.54, 1.00 }, { 0.38, 0.90, 0.62 }, { 0.30, 0.86, 0.86 } }
f.KIND_COLORS = { brawl = { 1.00, 0.40, 0.36 }, weekly = { 1.00, 0.78, 0.28 }, lock = { 0.84, 0.60, 1.00 }, reset = { 0.62, 0.70, 0.86 },
                  raid = { 1.00, 0.56, 0.20 } }
-- four switches in Settings: festivals / weekly events (brawls, bonus events, timewalking) / raid schedule (opening, resets, lockouts)
f.KIND_SETTING = { fest = "holidays", brawl = "showWeekly", weekly = "showWeekly", lock = "showRaid", reset = "showRaid", raid = "showRaid" }
-- the game calendar's own filters for each switch: turned on with it, otherwise the game sends nothing to show
f.KIND_CVARS = { holidays = { "calendarShowHolidays", "calendarShowDarkmoon" },
                 showWeekly = { "calendarShowWeeklyHolidays", "calendarShowBattlegrounds" },
                 showRaid = { "calendarShowLockouts", "calendarShowResets" } }
function f.EnableGameFilters(key)
    local changed
    for _, cv in ipairs(f.KIND_CVARS[key] or {}) do
        local ok, cur = pcall(GetCVar, cv)
        if ok and cur ~= nil and cur ~= "1" then
            if pcall(SetCVar, cv, "1") then changed = true end
        end
    end
    -- ask the game for the calendar again so the new entries come in (CALENDAR_UPDATE_EVENT_LIST → snapshot)
    if changed and C_Calendar and C_Calendar.OpenCalendar then pcall(C_Calendar.OpenCalendar) end
end

-- current season only (previous seasons are left out on purpose). us = the opening day in the Americas;
-- every region opens with its own weekly reset: Europe one day later, Korea/Taiwan two days later.
-- Update this list when a new season or raid comes out.
f.SEASON = {
    { name = T("The Venomous Abyss"), us = { 2026, 8, 18 } }, -- Midnight Season 2: Normal, Heroic, Mythic, LFR wing 1
}
f.REGION_SHIFT = { [1] = 0, [2] = 2, [3] = 1, [4] = 2, [5] = 2 } -- GetCurrentRegion(): US, KR, EU, TW, CN
function f.RaidOpenDate(r)
    local shift = f.REGION_SHIFT[(GetCurrentRegion and GetCurrentRegion()) or 1] or 0
    local t = date("*t", time({ year = r.us[1], month = r.us[2], day = r.us[3] + shift, hour = 12 }))
    return t.year, t.month, t.day
end
-- days between two calendar dates (noon to noon, so daylight saving doesn't matter)
function f.DaysBetween(y1, m1, d1, y2, m2, d2)
    return math.floor((time({ year = y2, month = m2, day = d2, hour = 12 }) - time({ year = y1, month = m1, day = d1, hour = 12 })) / 86400 + 0.5)
end
function f.HolidayColor(title)
    local n = 0
    for i = 1, #title do n = (n * 31 + string.byte(title, i)) % 997 end
    return f.HOL_COLORS[n % #f.HOL_COLORS + 1]
end
function f.HolidayKind(h)
    if h.r then return "reset" end
    local t = string.lower(h.t or "")
    if t:find("난투", 1, true) or t:find("brawl", 1, true) then return "brawl" end
    for _, k in ipairs({ "개방", "opens", "unlock", "시즌 시작", "season" }) do
        if t:find(k, 1, true) then return "raid" end -- the game's own raid/season opening entries
    end
    for _, k in ipairs({ "보너스", "시간여행", "bonus", "timewalking" }) do
        if t:find(k, 1, true) then return "weekly" end
    end
    return "fest"
end
function f.ShowKind(kind) return DB and DB.settings[f.KIND_SETTING[kind]] and true or false end
-- everything to draw on one day: { key, label, kind, s, col, tip = { lines } }
function f.DayItems(y, m, d)
    local out = {}
    if not DB then return out end
    local dk = DateKey(y, m, d)
    local resets = {}
    for _, h in ipairs((DB.holidays and DB.holidays[dk]) or {}) do
        if type(h) == "string" then h = { t = h } end -- saved by 2.1
        local kind = f.HolidayKind(h)
        if f.ShowKind(kind) then
            if kind == "reset" then
                resets[#resets + 1] = h.t
            else
                out[#out + 1] = { key = kind .. ":" .. h.t, label = h.t, kind = kind, s = h.s,
                    col = f.KIND_COLORS[kind] or f.HolidayColor(h.t) }
            end
        end
    end
    if #resets > 0 then
        out[#out + 1] = { key = "reset", label = T("Raid reset"), kind = "reset", col = f.KIND_COLORS.reset, tip = resets }
    end
    -- raid opening day (from the season list above; skipped when the game already has its own entry that day)
    if f.ShowKind("raid") then
        local has
        for _, it in ipairs(out) do if it.kind == "raid" then has = true end end
        for _, r in ipairs(f.SEASON) do
            local oy, om, od = f.RaidOpenDate(r)
            if not has and oy == y and om == m and od == d then
                out[#out + 1] = { key = "raid:" .. r.name, label = string.format(T("%s opens"), r.name), kind = "raid", col = f.KIND_COLORS.raid }
            end
        end
    end
    if f.ShowKind("lock") then
        local byRaid, order = {}, {}
        for ck, c in pairs(DB.chars) do
            for _, l in ipairs((c.lockouts and c.lockouts[dk]) or {}) do
                local name = l.t .. ((l.d and l.d ~= "") and (" (" .. l.d .. ")") or "")
                if not byRaid[name] then byRaid[name] = {}; order[#order + 1] = name end
                tinsert(byRaid[name], (string.match(ck, "^(.-)%-") or ck))
            end
        end
        if #order > 0 then
            table.sort(order)
            local tip = {}
            for _, n in ipairs(order) do table.sort(byRaid[n]); tip[#tip + 1] = n .. ": " .. table.concat(byRaid[n], ", ") end
            out[#out + 1] = { key = "lock", label = string.format(T("Lockouts end (%d)"), #order), kind = "lock", col = f.KIND_COLORS.lock, tip = tip }
        end
    end
    return out
end
-- give every entry a lane that it keeps for as long as it runs (so ribbons line up across days)
function f.LayoutLanes(y, m, numDays)
    local out, active = {}, {}
    for day = 1, numDays do
        local items, row, taken = f.DayItems(y, m, day), {}, {}
        for _, it in ipairs(items) do
            local ln = active[it.key]
            if ln and not taken[ln] then row[ln] = it; taken[ln] = true; it.lane = ln end
        end
        for _, it in ipairs(items) do
            if not it.lane then
                local ln = 1
                while taken[ln] do ln = ln + 1 end
                row[ln] = it; taken[ln] = true; it.lane = ln
            end
        end
        active = {}
        local mx = 0
        for ln, it in pairs(row) do active[it.key] = ln; if ln > mx then mx = ln end end
        out[day] = { lanes = row, max = mx, items = items }
    end
    -- where a ribbon starts / ends (entries running in from the previous month keep going)
    for day = 1, numDays do
        for ln, it in pairs(out[day].lanes) do
            local p, n = out[day - 1] and out[day - 1].lanes[ln], out[day + 1] and out[day + 1].lanes[ln]
            it.first = not (p and p.key == it.key) and not (day == 1 and (it.s == "ONGOING" or it.s == "END"))
            it.last = not (n and n.key == it.key) and not (day == numDays and (it.s == "ONGOING" or it.s == "START"))
        end
    end
    return out
end

f:SetSize(FRAME_W, FRAME_H)
f:SetPoint("CENTER")
f:SetMovable(true)
f:EnableMouse(true)
f:SetClampedToScreen(true)
f:RegisterForDrag("LeftButton")
f:SetScript("OnDragStart", f.StartMoving)
f:SetScript("OnDragStop", f.StopMovingOrSizing)
f:SetFrameStrata("HIGH")
f:Hide()
if f.SetTitle then f:SetTitle(T("Warband Calendar")) elseif f.TitleText then f.TitleText:SetText(T("Warband Calendar")) end
tinsert(UISpecialFrames, "WarbandCalendarFrame") -- close with ESC

-- dark opaque background (readability)
-- (a child created after the template's Inset frame, so it draws on top)
local bgFrame = CreateFrame("Frame", nil, f)
bgFrame:SetPoint("TOPLEFT", f, "TOPLEFT", 6, -26)
bgFrame:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -6, 6)
local bgDark = bgFrame:CreateTexture(nil, "BACKGROUND")
bgDark:SetAllPoints()
bgDark:SetColorTexture(0.03, 0.03, 0.05, 0.97)

-- font strings live in a separate frame so they draw above the background
-- (text on the parent would sit under the child background and be hidden)
local ui = CreateFrame("Frame", nil, f)
ui:SetAllPoints()
if f.Inset then f.Inset:Hide() end

local viewMonth, viewYear, selDay
local selKey -- key of the event selected in the right panel

local Refresh -- forward declarations
local OpenDetail

local function GoToday()
    local t = C_DateAndTime.GetCurrentCalendarTime()
    viewMonth, viewYear, selDay = t.month, t.year, t.monthDay
end

---------------------------------------------------------------------
-- Header (previous/next month, title, today)
---------------------------------------------------------------------
local title = FS(ui, 24, "CENTER")
title:SetPoint("TOP", f, "TOP", -140, -40)

local function ShiftMonth(delta)
    if not viewMonth then GoToday() end
    viewMonth = viewMonth + delta
    if viewMonth < 1 then viewMonth, viewYear = 12, viewYear - 1 end
    if viewMonth > 12 then viewMonth, viewYear = 1, viewYear + 1 end
    selDay = nil
    Refresh()
end

local prev = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
prev:SetSize(36, 28); prev:SetText("<")
prev:SetPoint("RIGHT", title, "LEFT", -28, 0)
prev:SetScript("OnClick", function() ShiftMonth(-1) end)

local nextBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
nextBtn:SetSize(36, 28); nextBtn:SetText(">")
nextBtn:SetPoint("LEFT", title, "RIGHT", 28, 0)
nextBtn:SetScript("OnClick", function() ShiftMonth(1) end)

-- current raid: week number and day count since it opened (Settings → Calendar display)
f.raidWeek = FS(ui, 12, "RIGHT")
f.raidWeek:SetPoint("TOPRIGHT", f, "TOPLEFT", GRID_X + 7 * CELL_W - 4, -34)
f.raidWeek:SetWidth(200); f.raidWeek:SetJustifyV("TOP")
function f.UpdateRaidWeek()
    if not DB or DB.settings.raidWeek == false then f.raidWeek:SetText(""); return end
    local now = C_DateAndTime.GetCurrentCalendarTime()
    local lines = {}
    for _, r in ipairs(f.SEASON) do
        local oy, om, od = f.RaidOpenDate(r)
        local days = f.DaysBetween(oy, om, od, now.year, now.month, now.monthDay)
        if days >= 0 then
            -- week 1 = the opening week (a new week starts on every weekly reset day)
            lines[#lines + 1] = "|cffff9a40" .. r.name .. "|r\n" .. string.format(T("|cffffffffWeek %d|r  ·  day %d"), math.floor(days / 7) + 1, days + 1)
        else
            lines[#lines + 1] = "|cffff9a40" .. r.name .. "|r\n" .. string.format(T("opens in %d days"), -days)
        end
    end
    f.raidWeek:SetText(table.concat(lines, "\n"))
end

local todayBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
todayBtn:SetSize(64, 28); todayBtn:SetText(T("Today"))
todayBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X, -38)
todayBtn:SetScript("OnClick", function() GoToday(); Refresh() end)

for i, name in ipairs(WEEKDAYS) do
    local fs = FS(ui, 15, "CENTER")
    fs:SetPoint("TOP", f, "TOPLEFT", GRID_X + (i - 1) * CELL_W + CELL_W / 2, -84)
    fs:SetText(name)
    if i == 1 then fs:SetTextColor(1, 0.35, 0.35) elseif i == 7 then fs:SetTextColor(0.45, 0.65, 1) else fs:SetTextColor(1, 0.82, 0) end
end

---------------------------------------------------------------------
-- 42 day cells (2 event slots each: difficulty background + time/title in response color + accepted character)
---------------------------------------------------------------------
local cells = {}
for i = 1, 42 do
    local row, col = math.floor((i - 1) / 7), (i - 1) % 7
    local c = CreateFrame("Button", nil, f)
    c:SetSize(CELL_W - 3, CELL_H - 3)
    c:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X + col * CELL_W, GRID_Y - row * CELL_H)

    c.edge = c:CreateTexture(nil, "BACKGROUND", nil, -1)
    c.edge:SetPoint("TOPLEFT", -1, 1); c.edge:SetPoint("BOTTOMRIGHT", 1, -1)
    c.edge:SetColorTexture(0.32, 0.32, 0.4, 1)
    c.bg = c:CreateTexture(nil, "BACKGROUND")
    c.bg:SetAllPoints(); c.bg:SetColorTexture(0.1, 0.1, 0.14, 1)
    c.today = c:CreateTexture(nil, "BORDER")
    c.today:SetAllPoints(); c.today:SetColorTexture(0.2, 0.45, 1, 0.4); c.today:Hide()
    c.sel = c:CreateTexture(nil, "OVERLAY")
    c.sel:SetAllPoints(); c.sel:SetColorTexture(1, 1, 1, 0.18); c.sel:Hide()
    c:SetHighlightTexture(WHITE)
    c:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.14)

    c.num = FS(c, 14, "LEFT")
    c.num:SetPoint("TOPLEFT", 5, -4)
    c.num:SetTextColor(1, 0.82, 0)
    c.more = FS(c, 13, "RIGHT")
    c.more:SetPoint("TOPRIGHT", -5, -4)
    -- the game's own entries (festivals, brawls, lockouts...): soft ribbons, lane 1 behind the date row, more below it
    c.lanes = {}
    c.col = col
    -- hover a day: everything on it (the game's entries, then every event with my response and who accepted)
    c:SetScript("OnEnter", function(self)
        local evs = self.day and GetDay(viewYear, viewMonth, self.day) or {}
        if not ((self.dayItems and #self.dayItems > 0) or #evs > 0) then return end
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine(string.format(T("%d/%d"), viewMonth, self.day or 0), 1, 0.82, 0)
        for _, it in ipairs(self.dayItems or {}) do
            GameTooltip:AddLine(it.label, 0.55 + it.col[1] * 0.45, 0.55 + it.col[2] * 0.45, 0.55 + it.col[3] * 0.45)
            for _, l in ipairs(it.tip or {}) do GameTooltip:AddLine("   " .. l, 0.85, 0.85, 0.88) end
        end
        for _, ev in ipairs(evs) do
            local col = DiffColor(ev) or NEUTRAL
            GameTooltip:AddLine(string.format("|cff%02x%02x%02x|||r ", Byte(col[1]), Byte(col[2]), Byte(col[3]))
                .. Paint(string.format("%02d:%02d %s", ev.hour, ev.minute, DispTitle(ev)), MyKind(ev)))
            local acc = AcceptedLine(ev)
            if acc and acc ~= "" then GameTooltip:AddLine("     " .. acc, 1, 1, 1) end
        end
        GameTooltip:Show()
    end)
    c:SetScript("OnLeave", function() GameTooltip:Hide() end)

    c.slots = {}
    for j = 1, 4 do
        local y = -22 - (j - 1) * (SLOT_H + 2)
        local s = {}
        s.bg = c:CreateTexture(nil, "ARTWORK")
        s.bg:SetPoint("TOPLEFT", c, "TOPLEFT", 1, y)
        s.bg:SetPoint("TOPRIGHT", c, "TOPRIGHT", -1, y)
        s.bg:SetHeight(SLOT_H)
        s.bg:Hide()
        s.time = FS(c, 12, "LEFT")
        s.time:SetPoint("TOPLEFT", c, "TOPLEFT", 4, y - 3)
        s.time:SetWidth(CELL_W - 10); s.time:SetWordWrap(false)
        s.lock = FS(c, 10, "RIGHT")
        s.lock:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, y - 5)
        s.lock:SetText(T("|cffffd100Locked|r")); s.lock:Hide()
        s.warn = FS(c, 10, "RIGHT")
        s.warn:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, y - 19)
        s.warn:SetText(T("|cffff9f1aOverlap|r")); s.warn:Hide()
        s.name = FS(c, 12, "LEFT")
        s.name:SetPoint("TOPLEFT", c, "TOPLEFT", 4, y - 18)
        s.name:SetWidth(CELL_W - 10); s.name:SetWordWrap(false)
        c.slots[j] = s
    end

    -- clicking a day shows that day (even from the Upcoming tab) and opens its top event
    c:SetScript("OnClick", function(self)
        selDay = self.day; selKey = nil; f.panelMode = "day"; Refresh()
        local top = selDay and GetDay(viewYear, viewMonth, selDay)[1]
        local det = WarbandCalendarDetail -- the detail window is created further down
        if top then OpenDetail(top) elseif det and det:IsShown() then det:Hide() end
    end)
    cells[i] = c
end

---------------------------------------------------------------------
-- Right panel (events of the selected day)
---------------------------------------------------------------------
-- Right panel: tabs (selected day / upcoming) + card list
-- (built inside a function because of the local variable limit; only what's needed hangs off f)
f.panelMode = "day"
local panelTitle = FS(ui, 16, "LEFT")
panelTitle:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + 2, -80)
panelTitle:SetWidth(PANEL_W - 132); panelTitle:SetWordWrap(false)

;(function()
    local ROW_H, GAP, LIST_Y = 46, 4, -108   -- ROW_H = height without the third line (my characters)
    local DAY_ROWS = 5                       -- selected day: show only what fits above the note box
    local DAY_BOTTOM = -360                  -- lowest point of the selected-day list (the note box is below)
    local UP_H = 466                         -- upcoming: scrolls down to the legend

    -- tabs: flat buttons + gold line under the active one
    f.tabs = {}
    local tw = math.floor((PANEL_W - 4) / 2)
    for i, tb in ipairs({ { m = "day", s = T("Selected day") }, { m = "up", s = T("Upcoming") } }) do
        local b = CreateFrame("Button", nil, f)
        b:SetSize(tw, 28)
        b:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + (i - 1) * (tw + 4), -40)
        b.bg = b:CreateTexture(nil, "BACKGROUND"); b.bg:SetAllPoints()
        b.line = b:CreateTexture(nil, "ARTWORK")
        b.line:SetPoint("BOTTOMLEFT"); b.line:SetPoint("BOTTOMRIGHT"); b.line:SetHeight(2)
        b.line:SetColorTexture(1, 0.82, 0, 1)
        b:SetHighlightTexture(WHITE); b:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.06)
        b.text = FS(b, 13, "CENTER"); b.text:SetPoint("CENTER", 0, 1)
        b.label = tb.s
        function b:SetActive(on, extra)
            self.bg:SetColorTexture(1, 1, 1, on and 0.10 or 0.04)
            self.line:SetShown(on)
            self.text:SetText((on and "|cffffffff" or "|cff9a9aa8") .. self.label .. "|r" .. (extra or ""))
        end
        b:SetScript("OnClick", function() f.panelMode = tb.m; selKey = nil; Refresh() end)
        f.tabs[tb.m] = b
    end

    local function DiffHex(idx)
        local c = DIFFICULTY[idx].color
        return string.format("%02x%02x%02x", Byte(c[1]), Byte(c[2]), Byte(c[3]))
    end

    local function OnRowClick(self)
        local ev = self.ev
        if not ev then return end
        if self.mode == "up" and ev.dateKey then
            -- event on another day (or month) → move to that date, then open it
            local yy, mm, ddd = string.match(ev.dateKey, "^(%d+)-(%d+)-(%d+)")
            viewYear, viewMonth, selDay = tonumber(yy), tonumber(mm), tonumber(ddd)
            f.panelMode = "day"
        end
        selKey = ev.key
        Refresh()
        local open = ev
        for _, e in ipairs(GetDay(viewYear, viewMonth, selDay or 0)) do
            if e.key == ev.key then open = e; break end
        end
        OpenDetail(open)
    end

    -- card row: difficulty stripe | (date) | time·title / difficulty·count·accepted character | time left
    local function MakeRow(parent, w)
        local r = CreateFrame("Button", nil, parent)
        r:SetSize(w, ROW_H)
        r.bg = r:CreateTexture(nil, "BACKGROUND"); r.bg:SetAllPoints()
        r.bg:SetColorTexture(0.10, 0.10, 0.15, 0.95)
        r.sel = r:CreateTexture(nil, "BORDER"); r.sel:SetAllPoints()
        r.sel:SetColorTexture(1, 0.82, 0, 0.12); r.sel:Hide()
        r.stripe = r:CreateTexture(nil, "ARTWORK")
        r.stripe:SetPoint("TOPLEFT"); r.stripe:SetPoint("BOTTOMLEFT"); r.stripe:SetWidth(4)
        r:SetHighlightTexture(WHITE); r:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.07)
        r.d1 = FS(r, 12, "CENTER"); r.d1:SetPoint("TOPLEFT", 5, -8); r.d1:SetWidth(50); r.d1:SetWordWrap(false)
        r.d2 = FS(r, 11, "CENTER"); r.d2:SetPoint("TOPLEFT", 5, -27); r.d2:SetWidth(50)
        r.a = FS(r, 13, "LEFT"); r.a:SetWordWrap(false)
        r.b = FS(r, 11, "LEFT"); r.b:SetWordWrap(false)
        r.tag = FS(r, 10, "RIGHT"); r.tag:SetPoint("TOPRIGHT", -8, -8)
        r.c = FS(r, 11, "LEFT"); r.c:SetWordWrap(true); r.c:SetJustifyV("TOP")
        if r.c.SetMaxLines then r.c:SetMaxLines(2) end
        r.when = FS(r, 11, "RIGHT"); r.when:SetPoint("TOPRIGHT", -8, -27)
        r.when:SetTextColor(0.62, 0.62, 0.70)
        r.w = w
        r:SetScript("OnClick", OnRowClick)
        r:Hide()
        return r
    end

    function f.RenderRow(r, ev, mode)
        r.ev, r.mode = ev, mode
        local col = DiffColor(ev) or NEUTRAL
        r.stripe:SetColorTexture(col[1], col[2], col[3], 1)
        local x = 12
        if mode == "up" then
            x = 58
            local wd = tonumber(date("%w", ev.ts or time())) + 1
            r.d1:SetText(string.format("%d/%d", ev.month or 0, ev.day or 0))
            r.d2:SetText((wd == 1 and "|cffff6060" or wd == 7 and "|cff70a0ff" or "|cffb0b0b8") .. (WEEKDAYS[wd] or "?") .. "|r")
            r.d1:Show(); r.d2:Show()
        else
            r.d1:Hide(); r.d2:Hide()
        end
        -- small marks on the right: locked / overlap / note
        local tags = {}
        if ev.locked then tags[#tags + 1] = T("|cffffd100Locked|r") end
        if ev.overlap then tags[#tags + 1] = T("|cffff9f1aOverlap|r") end
        if DB.memos[ev.key] then tags[#tags + 1] = T("|cff66ccffNote|r") end
        r.tag:SetText(table.concat(tags, " "))
        -- time left (upcoming only)
        local when = ""
        if mode == "up" and ev.ts then
            local mins = math.floor((ev.ts - f.RealmOffset() - time()) / 60 + 0.5) -- realm time → real moment
            if mins <= 0 then when = T("|cff4ee88aIn progress|r")
            elseif mins < 60 then when = "|cffff9f1a" .. mins .. T(" min|r")
            elseif mins < 1440 then when = math.floor(mins / 60) .. T("h")
            else when = math.floor(mins / 1440) .. T("d") end
        end
        r.when:SetText(when)
        local tagW = (#tags > 0) and (#tags * 26 + 4) or 0
        local whenW = (when ~= "") and 54 or 0
        r.a:ClearAllPoints(); r.a:SetPoint("TOPLEFT", x, -7); r.a:SetWidth(r.w - x - 8 - tagW)
        r.b:ClearAllPoints(); r.b:SetPoint("TOPLEFT", x, -27); r.b:SetWidth(r.w - x - 8 - whenW)
        r.a:SetText(string.format("|cffd0d0d8%02d:%02d|r  ", ev.hour, ev.minute) .. Paint(DispTitle(ev), MyKind(ev)))
        -- second line: difficulty · raid accepted/target
        local parts = {}
        local idx = LG.Diff(ev.key, DB.info[ev.key], ev.title)
        if idx then parts[#parts + 1] = "|cff" .. DiffHex(idx) .. DIFFICULTY[idx].name .. "|r" end
        local tgt, acc = TargetSize(ev), AcceptedCount(ev.key)
        if tgt and acc then
            parts[#parts + 1] = string.format(T("|cffb0b0b8Joined|r |cff%s%d/%d|r"), acc >= tgt and "4ee88a" or "ffab40", acc, tgt)
        elseif acc then
            parts[#parts + 1] = string.format(T("|cffb0b0b8Joined|r %d"), acc)
        end
        r.b:SetText(table.concat(parts, "   "))
        -- third line: my characters invited to this event and their responses (e.g. Monktank(Confirmed) Paltank(Invited))
        r.c:ClearAllPoints(); r.c:SetPoint("TOPLEFT", x, -45); r.c:SetWidth(r.w - x - 8)
        r.c:SetText(AllCharsLine(ev))
        local lines = ((r.c:GetStringHeight() or 0) > 17) and 2 or 1
        local h = ROW_H + 2 + lines * 15
        r:SetHeight(h)
        r:Show()
        return h
    end

    -- selected day: 5 fixed rows
    f.dayRows = {}
    for j = 1, DAY_ROWS do
        local r = MakeRow(f, PANEL_W)
        r:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, LIST_Y - (j - 1) * (ROW_H + GAP))
        f.dayRows[j] = r
    end

    -- upcoming: list scrolled with the mouse wheel
    local sf = CreateFrame("ScrollFrame", nil, f)
    sf:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, LIST_Y)
    sf:SetSize(PANEL_W, UP_H)
    local content = CreateFrame("Frame", nil, sf)
    content:SetSize(PANEL_W, 10)
    sf:SetScrollChild(content)
    sf:EnableMouseWheel(true)
    sf:SetScript("OnMouseWheel", function(self, delta)
        local maxS = math.max(0, content:GetHeight() - UP_H)
        local v = math.min(maxS, math.max(0, (self:GetVerticalScroll() or 0) - delta * 60))
        self:SetVerticalScroll(v)
        f.upMore:SetShown(v < maxS - 1)
    end)
    sf:Hide()
    f.upSF, f.upContent, f.upRows = sf, content, {}
    f.upMore = FS(ui, 11, "CENTER")
    f.upMore:SetPoint("TOP", sf, "BOTTOM", 0, -2); f.upMore:SetWidth(PANEL_W)
    f.upMore:SetText(T("|cff9a9aa8▼ Scroll for more|r")); f.upMore:Hide()
    f.upEmpty = FS(ui, 13, "CENTER")
    f.upEmpty:SetPoint("TOP", sf, "TOP", 0, -40); f.upEmpty:SetWidth(PANEL_W)
    f.upEmpty:SetText(T("|cff9a9aa8No events in this period|r")); f.upEmpty:Hide()

    -- selected day: stack cards of different heights, only above the note box. returns how many were shown
    -- the game calendar's own entries on the selected day (festivals, weekly events, raid schedule), above its events
    f.itemRows = {}
    function f.RenderDayItems(items, y)
        items = items or {}
        for i = 1, math.max(#items, #f.itemRows) do
            local it, r = items[i], f.itemRows[i]
            if it then
                if not r then
                    r = CreateFrame("Frame", nil, f)
                    r:SetSize(PANEL_W, 20)
                    r.bg = r:CreateTexture(nil, "BACKGROUND"); r.bg:SetAllPoints()
                    r.bar = r:CreateTexture(nil, "ARTWORK")
                    r.bar:SetPoint("TOPLEFT"); r.bar:SetPoint("BOTTOMLEFT"); r.bar:SetWidth(3)
                    r.text = FS(r, 12, "LEFT"); r.text:SetPoint("LEFT", 9, 0)
                    r.text:SetWidth(PANEL_W - 14); r.text:SetWordWrap(false)
                    r:EnableMouse(true)
                    r:SetScript("OnEnter", function(self)
                        local t = self.it
                        if not t then return end
                        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
                        GameTooltip:AddLine(t.label, 0.6 + t.col[1] * 0.4, 0.6 + t.col[2] * 0.4, 0.6 + t.col[3] * 0.4)
                        for _, l in ipairs(t.tip or {}) do GameTooltip:AddLine(l, 1, 1, 1) end
                        GameTooltip:Show()
                    end)
                    r:SetScript("OnLeave", function() GameTooltip:Hide() end)
                    f.itemRows[i] = r
                end
                local c = it.col
                r.it = it
                r.bg:SetColorTexture(c[1], c[2], c[3], 0.16)
                r.bar:SetColorTexture(c[1], c[2], c[3], 0.95)
                r.text:SetTextColor(0.6 + c[1] * 0.4, 0.6 + c[2] * 0.4, 0.6 + c[3] * 0.4)
                r.text:SetText(it.label .. ((it.tip and #it.tip > 0) and ("  |cff9a9aa8" .. table.concat(it.tip, ", ") .. "|r") or ""))
                r:ClearAllPoints(); r:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, y)
                r:Show()
                y = y - 23
            elseif r then
                r.it = nil; r:Hide()
            end
        end
        return y
    end

    function f.RenderDay(list, selKey2, items)
        local y, shown = LIST_Y, 0
        y = f.RenderDayItems(items, y)
        for j, r in ipairs(f.dayRows) do
            local ev = list[j]
            if ev then
                r:ClearAllPoints(); r:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, y)
                local h = f.RenderRow(r, ev, "day")
                if y - h < DAY_BOTTOM and shown > 0 then
                    r.ev = nil; r:Hide()
                else
                    shown = shown + 1
                    y = y - h - GAP
                    r.sel:SetShown(ev.key == selKey2)
                end
            else
                r.ev = nil; r.sel:Hide(); r:Hide()
            end
        end
        return shown
    end

    function f.RenderUpcoming(list)
        local y = 0
        for i, ev in ipairs(list) do
            local r = f.upRows[i]
            if not r then
                r = MakeRow(content, PANEL_W)
                f.upRows[i] = r
            end
            r:ClearAllPoints(); r:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -y)
            y = y + f.RenderRow(r, ev, "up") + GAP
        end
        for i = #list + 1, #f.upRows do f.upRows[i]:Hide() end
        local h = math.max(y - GAP, 1)
        content:SetHeight(h)
        sf:SetVerticalScroll(0)
        f.upMore:SetShown(h > UP_H)
        f.upEmpty:SetShown(#list == 0)
    end
end)()

-- notes of the selected event: top = event description, bottom = my private note
local pm = {}
f.panelMemo = pm
local MEMO_Y = -366
pm.descLabel = FS(ui, 13, "LEFT")
pm.descLabel:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, MEMO_Y)
pm.descLabel:SetText(T("|cffffd100Event description|r"))
pm.descSF = CreateFrame("ScrollFrame", nil, f, "UIPanelScrollFrameTemplate")
pm.descSF:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, MEMO_Y - 18)
pm.descSF:SetSize(PANEL_W - 26, 76)
local pmDescBg = pm.descSF:CreateTexture(nil, "BACKGROUND")
pmDescBg:SetAllPoints(); pmDescBg:SetColorTexture(1, 1, 1, 0.07)
pm.descChild = CreateFrame("Frame", nil, pm.descSF)
pm.descChild:SetSize(PANEL_W - 30, 76)
pm.descSF:SetScrollChild(pm.descChild)
pm.desc = FS(pm.descChild, 13, "LEFT", "")
pm.desc:SetPoint("TOPLEFT", 4, -3); pm.desc:SetWidth(PANEL_W - 38)
pm.desc:SetJustifyV("TOP"); pm.desc:SetWordWrap(true)

pm.myLabel = FS(ui, 13, "LEFT")
pm.myLabel:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, MEMO_Y - 102)
pm.myLabel:SetText(T("|cffffd100My private note|r"))
pm.boxBg = CreateFrame("Frame", nil, f)
pm.boxBg:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, MEMO_Y - 122)
pm.boxBg:SetSize(PANEL_W, 70)
local pmBoxT = pm.boxBg:CreateTexture(nil, "BACKGROUND")
pmBoxT:SetAllPoints(); pmBoxT:SetColorTexture(1, 1, 1, 0.1)
pm.box = CreateFrame("EditBox", nil, pm.boxBg)
pm.box:SetMultiLine(true); pm.box:SetAutoFocus(false); pm.box:SetMaxLetters(300)
pm.box:SetFont(FONT, 13, "")
RegFont(pm.box, 13, "")
pm.box:SetPoint("TOPLEFT", pm.boxBg, "TOPLEFT", 5, -5)
pm.box:SetPoint("BOTTOMRIGHT", pm.boxBg, "BOTTOMRIGHT", -5, 5)
pm.box:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

pm.save = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
pm.save:SetSize(56, 22); pm.save:SetText(T("Save"))
pm.save:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + PANEL_W - 118, MEMO_Y - 98)
pm.save:SetScript("OnClick", function()
    if selKey then SetMemo(selKey, pm.box:GetText(), true) end
end)
pm.del = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
pm.del:SetSize(56, 22); pm.del:SetText(T("Delete"))
pm.del:SetPoint("LEFT", pm.save, "RIGHT", 4, 0)
pm.del:SetScript("OnClick", function()
    if selKey then SetMemo(selKey, "", true) end
end)

local legend = FS(ui, 12, "LEFT")
legend:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", PANEL_X, 58)
legend:SetWidth(PANEL_W); legend:SetWordWrap(true)
legend:SetText(T("|cffff8000Mythic|r  |cffa335eeHeroic|r  |cff0070ddNormal|r  (background)\n")
    .. Paint(T("Accepted"), "accept") .. "  " .. Paint(T("Tentative"), "tentative") .. "  " .. Paint(T("Declined"), "decline") .. T("  (title)"))

local footer = FS(ui, 11, "LEFT", "")
footer:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", PANEL_X, 20)
footer:SetWidth(PANEL_W); footer:SetTextColor(0.7, 0.7, 0.7)

---------------------------------------------------------------------
-- Drawing
---------------------------------------------------------------------
-- move a cell's two event slots down when ribbons take room (y0 = top of the first slot)
-- compact = one line per event ("21:00 Mythic", no character line) for busy days
f.SLOT_C = 16
function f.PlaceSlots(c, y0, compact)
    if c.y0 == y0 and c.compact == compact then return end
    c.y0, c.compact = y0, compact
    for j, sl in ipairs(c.slots) do
        local y = y0 - (j - 1) * (compact and (f.SLOT_C + 1) or (SLOT_H + 2))
        sl.bg:ClearAllPoints()
        sl.bg:SetPoint("TOPLEFT", c, "TOPLEFT", 1, y); sl.bg:SetPoint("TOPRIGHT", c, "TOPRIGHT", -1, y)
        sl.bg:SetHeight(compact and f.SLOT_C or SLOT_H)
        sl.time:ClearAllPoints(); sl.time:SetPoint("TOPLEFT", c, "TOPLEFT", 4, y - (compact and 2 or 3))
        sl.lock:ClearAllPoints(); sl.lock:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, y - 5)
        sl.warn:ClearAllPoints(); sl.warn:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, y - 19)
        sl.name:ClearAllPoints(); sl.name:SetPoint("TOPLEFT", c, "TOPLEFT", 4, y - 18)
    end
end

-- ribbons in a cell: lane 1 sits behind the date row with its name; lanes 2+ are thin color lines below it
-- (5 px each) so busy days keep room for events. Simple view (Settings): every lane a thin line, no names.
f.LANE_THIN = 5
function f.LaneRoom(lay)    -- height the ribbons take below the date row
    if not lay or lay.max == 0 then return 0 end
    return (DB.settings.ribbonSimple and lay.max or (lay.max - 1)) * f.LANE_THIN
end
function f.DrawLanes(c, lay, day, hasMore)
    c.dayItems = lay and lay.items or nil
    local used, simple = {}, DB.settings.ribbonSimple
    for ln, it in pairs((lay and lay.lanes) or {}) do
        local thin = simple or ln > 1
        local k = simple and ln or (ln - 1)               -- index among the thin lines
        local top = thin and (-20 - (k - 1) * f.LANE_THIN) or -3
        local h = thin and (f.LANE_THIN - 1) or 16
        if -top + h <= CELL_H - 3 then -- lanes that don't fit stay in the tooltip
            local L = c.lanes[ln]
            if not L then
                L = { bar = c:CreateTexture(nil, "BORDER", nil, 1), cap = c:CreateTexture(nil, "BORDER", nil, 2),
                      text = FS(c, ln == 1 and 10 or 9, "LEFT") }
                L.cap:SetWidth(3); L.text:SetWordWrap(false)
                c.lanes[ln] = L
            end
            local hc = it.col
            L.bar:ClearAllPoints()
            L.bar:SetPoint("TOPLEFT", c, "TOPLEFT", it.first and 2 or 0, top)
            -- +3 bridges the gap to the next day (not past the last column)
            L.bar:SetPoint("BOTTOMRIGHT", c, "TOPRIGHT", (it.last or c.col == 6) and -2 or 3, top - h)
            L.bar:SetColorTexture(hc[1], hc[2], hc[3], thin and 0.75 or 0.26)
            L.cap:ClearAllPoints()
            L.cap:SetPoint("TOPLEFT", L.bar, "TOPLEFT"); L.cap:SetPoint("BOTTOMLEFT", L.bar, "BOTTOMLEFT")
            L.cap:SetColorTexture(hc[1], hc[2], hc[3], 0.95)
            L.cap:SetShown(it.first and not thin)
            -- the name on the first day, and again at the start of each week row / month
            local named = not thin and (it.first or c.col == 0 or day == 1)
            L.text:ClearAllPoints()
            L.text:SetPoint("TOPLEFT", c, "TOPLEFT", 24, top - 3)
            L.text:SetWidth(CELL_W - (hasMore and 52 or 30))
            L.text:SetTextColor(0.6 + hc[1] * 0.4, 0.6 + hc[2] * 0.4, 0.6 + hc[3] * 0.4)
            L.text:SetText(named and it.label or "")
            L.bar:Show(); used[ln] = true
        end
    end
    for ln, L in pairs(c.lanes) do
        if not used[ln] then L.bar:Hide(); L.cap:Hide(); L.text:SetText("") end
    end
end

function Refresh()
    if not DB then return end
    if not viewMonth then GoToday() end

    -- don't call SetAbsMonth again for the same month (avoids an event loop)
    local cur = C_Calendar.GetMonthInfo()
    if not cur or cur.month ~= viewMonth or cur.year ~= viewYear then
        C_Calendar.SetAbsMonth(viewMonth, viewYear)
    end
    local info = C_Calendar.GetMonthInfo()
    if not info then return end

    title:SetText(FmtMonth(viewYear, viewMonth))
    local t = C_DateAndTime.GetCurrentCalendarTime()
    local offset = info.firstWeekday - 1 -- 1 = Sunday
    f.lanesLayout = f.LayoutLanes(viewYear, viewMonth, info.numDays)
    f.UpdateRaidWeek()

    for i, c in ipairs(cells) do
        local day = i - offset
        if day < 1 or day > info.numDays then
            c.day = nil; c:Hide()
        else
            c.day = day; c:Show()
            c.num:SetText(day)
            c.today:SetShown(t.year == viewYear and t.month == viewMonth and t.monthDay == day)
            c.sel:SetShown(day == selDay)

            local list = GetDay(viewYear, viewMonth, day)
            local lay = f.lanesLayout and f.lanesLayout[day]
            local room = f.LaneRoom(lay)
            -- two-line events while they fit; otherwise one line each (up to 4), the rest counted in +N
            local fit = math.min(2, math.max(0, math.floor((CELL_H + 2 - 22 - room) / (SLOT_H + 2))))
            local compact = #list > fit
            if compact then fit = math.min(4, math.max(0, math.floor((CELL_H - 22 - room) / (f.SLOT_C + 1)))) end
            f.PlaceSlots(c, -22 - room, compact)
            f.DrawLanes(c, lay, day, #list > fit)
            for j = 1, 4 do
                local s, ev = c.slots[j], (j <= fit) and list[j] or nil
                if ev and compact then
                    local col = DiffColor(ev) or NEUTRAL
                    s.bg:SetColorTexture(col[1] * 0.62, col[2] * 0.62, col[3] * 0.62, 0.85)
                    s.bg:Show()
                    s.time:SetText(Paint(string.format("%02d:%02d %s", ev.hour, ev.minute, DispTitle(ev)), MyKind(ev)))
                    s.time:SetWidth(CELL_W - 10)
                    s.lock:Hide(); s.warn:Hide(); s.name:SetText("")
                elseif ev then
                    local col = DiffColor(ev) or NEUTRAL
                    s.bg:SetColorTexture(col[1] * 0.62, col[2] * 0.62, col[3] * 0.62, 0.85) -- a bit darker so the text stands out
                    s.bg:Show()
                    s.time:SetText(Paint(string.format("%02d:%02d %s", ev.hour, ev.minute, DispTitle(ev)), MyKind(ev)))
                    s.time:SetWidth(ev.locked and (CELL_W - 44) or (CELL_W - 10))
                    s.lock:SetShown(ev.locked and true or false)
                    s.warn:SetShown(ev.overlap and true or false)
                    s.name:SetWidth(ev.overlap and (CELL_W - 44) or (CELL_W - 10))
                    s.name:SetText(AcceptedLine(ev))
                else
                    s.bg:Hide(); s.time:SetText(""); s.name:SetText(""); s.lock:Hide(); s.warn:Hide()
                end
            end
            c.more:SetText(#list > fit and ("+" .. (#list - fit)) or "")
        end
    end

    -- panel: that date for 'selected day', the next 30 days for 'upcoming'
    local upcoming = (f.panelMode == "up")
    local list = {}
    local selEv
    if upcoming then
        -- skip events that started more than 4 hours ago
        local cutoff = time() - 4 * 3600
        for _, ev in ipairs((f.Upcoming and f.Upcoming(30)) or {}) do
            if not ev.ts or ev.ts - f.RealmOffset() >= cutoff then list[#list + 1] = ev end
        end
        selKey = nil
        panelTitle:SetText(T("Upcoming"))
    elseif selDay then
        list = GetDay(viewYear, viewMonth, selDay)
        local keep
        for _, ev in ipairs(list) do if ev.key == selKey then keep = true end end
        if not keep then selKey = list[1] and list[1].key or nil end
        panelTitle:SetText(string.format(T("%d/%d"), viewMonth, selDay))
    else
        selKey = nil
        panelTitle:SetText("")
    end
    f.tabs.day:SetActive(not upcoming)
    f.tabs.up:SetActive(upcoming, (upcoming and #list > 0) and ("  |cffffd100" .. #list .. "|r") or nil)

    -- the note box only shows on 'selected day'
    for _, w in ipairs({ pm.descLabel, pm.descSF, pm.myLabel, pm.boxBg, pm.save, pm.del }) do
        if w then w:SetShown(not upcoming) end
    end

    f.upSF:SetShown(upcoming)
    if upcoming then
        for _, r in ipairs(f.dayRows) do r.ev = nil; r:Hide() end
        f.RenderDayItems(nil)
        f.RenderUpcoming(list)
    else
        f.upMore:Hide(); f.upEmpty:Hide()
        local shown = f.RenderDay(list, selKey, selDay and f.DayItems(viewYear, viewMonth, selDay) or nil)
        for j = 1, shown do if list[j].key == selKey then selEv = list[j] end end
        if #list > shown then
            panelTitle:SetText(string.format(T("%d/%d  |cffff9f1a+%d|r"), viewMonth, selDay, #list - shown))
        end
    end

    -- notes of the selected event (top: event description, bottom: my private note)
    if selEv then
        local meta = DB.info[selEv.key]
        local desc = meta and meta.desc
        pm.desc:SetText((desc and desc ~= "") and desc or T("|cff777777(No description, or not saved yet. Open the event once to save it.)|r"))
        pm.descChild:SetHeight(math.max((pm.desc:GetStringHeight() or 0) + 8, 76))
        if pm.memoKey ~= selKey then
            pm.memoKey = selKey
            pm.box:SetText(DB.memos[selKey] or "")
        end
    else
        pm.desc:SetText("")
        pm.memoKey = nil
        pm.box:SetText("")
    end

    local n = 0
    for _ in pairs(DB.chars) do n = n + 1 end
    local g = WarbandCalendarScores and WarbandCalendarScores.generated
    footer:SetText(string.format(T("Synced characters: %d\nLog data: %s"), n,
        (g and g > 0) and date("%m/%d %H:%M", g) or T("None")))
end

---------------------------------------------------------------------
-- Saving event details / rosters
---------------------------------------------------------------------
local queue, queued, tries = {}, {}, {}
local busy -- queue entry currently opened in the background
local ProcessQueue -- forward declaration

local function CacheEventInfo(info, key)
    if not info then return end
    local t = info.time
    key = key or (t and EventKey(DateKey(t.year, t.month, t.monthDay), t.hour, t.minute, info.title))
    if not key then return end
    local tex
    if info.textureIndex then
        local list = C_Calendar.EventGetTextures(info.eventType)
        tex = list and list[info.textureIndex]
    end
    local meta = { v = 2, etype = info.eventType, desc = info.description, creator = info.creator, locked = info.isLocked and true or nil }
    if tex then meta.label, meta.diffId = tex.title, tex.difficultyId end
    DB.info[key] = meta
    return meta
end

-- save the open event's invitees (name, class, status) → read by the Warcraft Logs script
local function CaptureRoster(key)
    if not key then return end
    local list = {}
    for i = 1, C_Calendar.GetNumInvites() do
        local inv = C_Calendar.EventGetInvite(i)
        if inv and inv.name then
            list[#list + 1] = { n = FullName(inv.name), c = inv.classFilename, s = inv.inviteStatus, m = inv.modStatus }
        end
    end
    if #list > 0 then DB.roster[key] = { updated = time(), list = list } end
end

function QueueEvent(offset, day, index, key)
    if not DB or queued[key] or (tries[key] or 0) >= 2 then return end
    local future = string.sub(key, 1, 10) >= date("%Y-%m-%d", time() + f.RealmOffset())
    local m0 = DB.info[key]
    local needInfo = not m0 or (m0.v or 1) < 2
    local r = DB.roster[key]
    local needRoster = future and (not r or time() - r.updated > 6 * 3600)
    if not (needInfo or needRoster) then return end
    queued[key] = true
    queue[#queue + 1] = { offset = offset, day = day, index = index, key = key }
end

---------------------------------------------------------------------
-- Event detail window (left: info/notes/summary/buttons, right: every invitee)
---------------------------------------------------------------------
local PRIORITY = { [1] = 1, [3] = 1, [6] = 1, [8] = 2, [5] = 3, [0] = 4, [7] = 4, [2] = 5, [4] = 5 }
local ROW_H = 20
local D_W = 800
local LEFT_W = 380
local RX = 408                -- x where the right (invitee) column starts
local R_W = D_W - RX - 16
local ROW_W = R_W - 28        -- row width minus the scrollbar

local d = CreateFrame("Frame", "WarbandCalendarDetail", f, "BasicFrameTemplateWithInset")
d:SetSize(D_W, 700)
d:SetPoint("TOPLEFT", f, "TOPRIGHT", 4, 0)
d:SetClampedToScreen(true)
d:Hide()
if d.SetTitle then d:SetTitle(T("Event details")) elseif d.TitleText then d.TitleText:SetText(T("Event details")) end
d:SetScript("OnHide", function() C_Calendar.CloseEvent() end)

local dBgFrame = CreateFrame("Frame", nil, d)
dBgFrame:SetPoint("TOPLEFT", d, "TOPLEFT", 6, -26)
dBgFrame:SetPoint("BOTTOMRIGHT", d, "BOTTOMRIGHT", -6, 6)
local dBg = dBgFrame:CreateTexture(nil, "BACKGROUND")
dBg:SetAllPoints()
dBg:SetColorTexture(0.03, 0.03, 0.05, 0.97)
local dui = CreateFrame("Frame", nil, d)
dui:SetAllPoints()
if d.Inset then d.Inset:Hide() end

local currentEv   -- GetDayEvent info of the open event
local currentLive -- { day, index } position in the live calendar
local canEdit = false

local function Label(text, x, y, size)
    local fs = FS(dui, size or 13, "LEFT")
    fs:SetPoint("TOPLEFT", x, y)
    fs:SetText(text)
    return fs
end

-- left column: event info
d.name = FS(dui, 22, "LEFT");    d.name:SetPoint("TOPLEFT", 16, -36);   d.name:SetWidth(LEFT_W)
d.when = FS(dui, 14, "LEFT");    d.when:SetPoint("TOPLEFT", 16, -66)
d.kind = FS(dui, 14, "LEFT");    d.kind:SetPoint("TOPLEFT", 16, -86);   d.kind:SetWidth(LEFT_W)
d.creator = FS(dui, 12, "LEFT"); d.creator:SetPoint("TOPLEFT", 16, -106); d.creator:SetTextColor(0.75, 0.75, 0.75)
d.lockBadge = FS(dui, 13, "RIGHT"); d.lockBadge:SetPoint("TOPLEFT", 150, -105); d.lockBadge:SetWidth(LEFT_W - 134)
d.warnBadge = FS(dui, 13, "RIGHT"); d.warnBadge:SetPoint("TOPLEFT", 120, -65); d.warnBadge:SetWidth(LEFT_W - 104)
d.warnBadge:SetWordWrap(false)

-- event description: scrolls when long
Label(T("|cffffd100Event description|r"), 16, -128)
local descSF = CreateFrame("ScrollFrame", nil, d, "UIPanelScrollFrameTemplate")
descSF:SetPoint("TOPLEFT", d, "TOPLEFT", 16, -146)
descSF:SetSize(LEFT_W - 36, 80)
local descBg = descSF:CreateTexture(nil, "BACKGROUND")
descBg:SetAllPoints(); descBg:SetColorTexture(1, 1, 1, 0.06)
local descChild = CreateFrame("Frame", nil, descSF)
descChild:SetSize(LEFT_W - 40, 80)
descSF:SetScrollChild(descChild)
d.desc = FS(descChild, 13, "LEFT", "")
d.desc:SetPoint("TOPLEFT", 4, -3); d.desc:SetWidth(LEFT_W - 48)
d.desc:SetJustifyV("TOP"); d.desc:SetWordWrap(true)

-- the event description is the calendar's shared note: its creator and moderators can edit it right here
d.descEditSF = CreateFrame("ScrollFrame", nil, d, "UIPanelScrollFrameTemplate")
d.descEditSF:SetPoint("TOPLEFT", d, "TOPLEFT", 16, -146)
d.descEditSF:SetSize(LEFT_W - 36, 80)
d.descEditBg = d.descEditSF:CreateTexture(nil, "BACKGROUND")
d.descEditBg:SetAllPoints(); d.descEditBg:SetColorTexture(1, 0.82, 0, 0.10)   -- a warm tint while editing
d.descEB = CreateFrame("EditBox", nil, d.descEditSF)
d.descEB:SetMultiLine(true); d.descEB:SetAutoFocus(false); d.descEB:SetMaxLetters(255)
d.descEB:SetFont(FONT, 13, ""); RegFont(d.descEB, 13, "")
d.descEB:SetWidth(LEFT_W - 48); d.descEB:SetHeight(80)
d.descEB:SetTextInsets(4, 4, 3, 3)
d.descEB:SetScript("OnEscapePressed", function() d.StopDescEdit() end)
d.descEditSF:SetScrollChild(d.descEB)
d.descEditSF:Hide()
d.descEditBtn = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.descEditBtn:SetSize(56, 22); d.descEditBtn:SetText(T("Edit"))
d.descEditBtn:SetPoint("TOPLEFT", d, "TOPLEFT", LEFT_W - 118, -124)
d.descEditBtn:SetScript("OnClick", function()
    if d.descEditSF:IsShown() then d.SaveDesc() else d.StartDescEdit() end
end)
d.descCancel = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.descCancel:SetSize(56, 22); d.descCancel:SetText(T("Cancel"))
d.descCancel:SetPoint("LEFT", d.descEditBtn, "RIGHT", 4, 0)
d.descCancel:SetScript("OnClick", function() d.StopDescEdit() end)
d.descCancel:Hide()
function d.StartDescEdit()
    if not canEdit then return end
    d.descEB:SetText(d.descText or "")
    descSF:Hide(); d.descEditSF:Show()
    d.descEditBtn:SetText(T("Save")); d.descCancel:Show()
    d.descEB:SetFocus(); d.descEB:SetCursorPosition(#(d.descText or ""))
end
function d.StopDescEdit()
    d.descEB:ClearFocus()
    d.descEditSF:Hide(); descSF:Show()
    d.descEditBtn:SetText(T("Edit")); d.descCancel:Hide()
end
-- saving an edit: set the description on the open event, then UpdateEvent (like locking)
function d.SaveDesc()
    local ok, info = pcall(C_Calendar.GetEventInfo)
    if not ok or not info or not d:IsShown() or d.stored or not canEdit then
        Say(T("Open the details of the event to edit first.")); return
    end
    local text = string.gsub(d.descEB:GetText() or "", "^%s*(.-)%s*$", "%1")
    local key = d.curKey
    ok = d.Cal("EventSetDescription", text) and d.Cal("UpdateEvent")   -- d.Cal: Cal is defined further down
    if not ok then
        Say(T("Couldn't save the description. WoW may have blocked it. Edit it in the Blizzard calendar."))
        return
    end
    d.descText = text
    d.desc:SetText(text ~= "" and text or T("|cff777777(No description)|r"))
    descChild:SetHeight(math.max((d.desc:GetStringHeight() or 0) + 8, 80))
    if key and DB.info[key] then DB.info[key].desc = text ~= "" and text or nil end
    d.StopDescEdit()
    Say(T("Description saved. Everyone invited sees it."))
end

-- my private note (saved per event, only visible to me)
Label(T("|cffffd100My private note|r"), 16, -234)
local memoBg = CreateFrame("Frame", nil, d)
memoBg:SetPoint("TOPLEFT", d, "TOPLEFT", 16, -254)
memoBg:SetSize(LEFT_W - 10, 64)
local memoT = memoBg:CreateTexture(nil, "BACKGROUND")
memoT:SetAllPoints(); memoT:SetColorTexture(1, 1, 1, 0.1)
d.memoBox = CreateFrame("EditBox", nil, memoBg)
d.memoBox:SetMultiLine(true); d.memoBox:SetAutoFocus(false); d.memoBox:SetMaxLetters(300)
d.memoBox:SetFont(FONT, 13, "")
RegFont(d.memoBox, 13, "")
d.memoBox:SetPoint("TOPLEFT", memoBg, "TOPLEFT", 5, -5)
d.memoBox:SetPoint("BOTTOMRIGHT", memoBg, "BOTTOMRIGHT", -5, 5)
d.memoBox:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

-- a note saved in the detail window or the right panel stays in sync
function SetMemo(key, text, announce)
    if not DB or not key then return end
    text = string.gsub(text or "", "^%s*(.-)%s*$", "%1")
    DB.memos[key] = (text ~= "") and text or nil
    if d.memoKey == key then d.memoBox:SetText(text) end
    if pm.memoKey == key then pm.box:SetText(text) end
    d.memoBox:ClearFocus(); pm.box:ClearFocus()
    if announce then Say(text ~= "" and T("Note saved.") or T("Note deleted.")) end
    if f:IsShown() then Refresh() end
end

local function SaveMemo(clear)
    SetMemo(d.curKey, clear and "" or (d.memoBox:GetText() or ""), true)
end

d.memoSave = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.memoSave:SetSize(56, 22); d.memoSave:SetText(T("Save"))
d.memoSave:SetPoint("TOPLEFT", d, "TOPLEFT", LEFT_W - 118, -230)
d.memoSave:SetScript("OnClick", function() SaveMemo(false) end)
d.memoDel = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.memoDel:SetSize(56, 22); d.memoDel:SetText(T("Delete"))
d.memoDel:SetPoint("LEFT", d.memoSave, "RIGHT", 4, 0)
d.memoDel:SetScript("OnClick", function() SaveMemo(true) end)

-- summary
d.sumStatus = FS(dui, 14, "LEFT"); d.sumStatus:SetPoint("TOPLEFT", 16, -330); d.sumStatus:SetWidth(LEFT_W)
d.sumTarget = FS(dui, 14, "LEFT"); d.sumTarget:SetPoint("TOPLEFT", 16, -352); d.sumTarget:SetWidth(LEFT_W)

-- every class as an icon (like the game's calendar): accepted classes in color with a count, missing ones in gray
local CLASS_TEX = "Interface\\GLUES\\CHARACTERCREATE\\UI-CHARACTERCREATE-CLASSES"
local CLASS_TC = {
    WARRIOR = { 0, 0.25, 0, 0.25 }, MAGE = { 0.25, 0.49609375, 0, 0.25 }, ROGUE = { 0.49609375, 0.7421875, 0, 0.25 },
    DRUID = { 0.7421875, 0.98828125, 0, 0.25 }, HUNTER = { 0, 0.25, 0.25, 0.5 }, SHAMAN = { 0.25, 0.49609375, 0.25, 0.5 },
    PRIEST = { 0.49609375, 0.7421875, 0.25, 0.5 }, WARLOCK = { 0.7421875, 0.98828125, 0.25, 0.5 },
    PALADIN = { 0, 0.25, 0.5, 0.75 }, DEATHKNIGHT = { 0.25, 0.49609375, 0.5, 0.75 }, MONK = { 0.49609375, 0.7421875, 0.5, 0.75 },
    DEMONHUNTER = { 0.7421875, 0.98828125, 0.5, 0.75 }, EVOKER = { 0, 0.25, 0.75, 1 },
}
d.classIcons = {}
for i, class in ipairs(ALL_CLASSES) do
    local b = CreateFrame("Frame", nil, d)
    b:SetSize(26, 26)
    b:SetPoint("TOPLEFT", d, "TOPLEFT", 16 + (i - 1) * 29, -376)
    b.icon = b:CreateTexture(nil, "ARTWORK")
    b.icon:SetAllPoints()
    local atlas = "classicon-" .. string.lower(class)
    if C_Texture and C_Texture.GetAtlasInfo and C_Texture.GetAtlasInfo(atlas) then
        b.icon:SetAtlas(atlas)
    else
        local tc = (CLASS_ICON_TCOORDS and CLASS_ICON_TCOORDS[class]) or CLASS_TC[class]
        b.icon:SetTexture(CLASS_TEX); b.icon:SetTexCoord(tc[1], tc[2], tc[3], tc[4])
    end
    b.count = b:CreateFontString(nil, "OVERLAY")
    b.count:SetFont(FONT, 12, "OUTLINE"); b.count:SetPoint("BOTTOMRIGHT", 2, -1)
    b.class = class
    b:EnableMouse(true)
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        local nm = (LOCALIZED_CLASS_NAMES_MALE and LOCALIZED_CLASS_NAMES_MALE[class]) or class
        local col = RAID_CLASS_COLORS and RAID_CLASS_COLORS[class]
        GameTooltip:AddLine(nm, col and col.r or 1, col and col.g or 1, col and col.b or 1)
        local names = self.names or {}
        if #names == 0 then
            GameTooltip:AddLine(T("Nobody accepted yet"), 0.6, 0.6, 0.6)
        else
            GameTooltip:AddLine(string.format(T("Accepted %d"), #names), 0.31, 0.91, 0.54)
            for _, n in ipairs(names) do GameTooltip:AddLine(n, 1, 1, 1) end
        end
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    d.classIcons[i] = b
end

-- fold/unfold the log details (remembered: DB.settings.sumOpen)
d.moreBtn = CreateFrame("Button", nil, d)
d.moreBtn:SetSize(LEFT_W, 20)
d.moreBtn:SetPoint("TOPLEFT", d, "TOPLEFT", 16, -408)
d.moreTxt = FS(d.moreBtn, 13, "LEFT"); d.moreTxt:SetPoint("LEFT", 0, 0)
d.sumMissing = FS(d.moreBtn, 13, "RIGHT"); d.sumMissing:SetPoint("RIGHT", -4, 0)
d.moreBtn:SetScript("OnClick", function()
    DB.settings.sumOpen = not DB.settings.sumOpen or nil
    d.ApplyFold()
    local st = WarbandCalendarSettings -- created further down
    if st and st:IsShown() and st.Refresh then st.Refresh() end
end)
d.moreBtn:SetScript("OnEnter", function() d.moreTxt:SetAlpha(0.75) end)
d.moreBtn:SetScript("OnLeave", function() d.moreTxt:SetAlpha(1) end)
d.sumLog = FS(dui, 14, "LEFT");    d.sumLog:SetPoint("TOPLEFT", 16, -432);    d.sumLog:SetWidth(LEFT_W)
d.sumRole = FS(dui, 14, "LEFT");   d.sumRole:SetPoint("TOPLEFT", 16, -454);   d.sumRole:SetWidth(LEFT_W)
function d.ApplyFold()
    local open = DB and DB.settings.sumOpen and true or false
    d.moreTxt:SetText(open and T("|cffffd100[-] Log details|r") or T("|cffffd100[+] Log details|r"))
    d.sumLog:SetShown(open); d.sumRole:SetShown(open)
end
d.note = FS(dui, 12, "LEFT"); d.note:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 16, 18)
d.note:SetSize(LEFT_W, 64); d.note:SetJustifyV("BOTTOM"); d.note:SetWordWrap(true)

-- top of the right column: which raid/difficulty the log scores use + mismatch warnings
d.logBase = FS(dui, 13, "LEFT")
d.logBase:SetPoint("TOPLEFT", RX + 6, -40)
d.logBase:SetSize(R_W - 124, 34); d.logBase:SetJustifyV("TOP"); d.logBase:SetWordWrap(true)
if d.logBase.SetMaxLines then d.logBase:SetMaxLines(2) end -- long warnings must not overlap the header below
d.logBtn = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.logBtn:SetSize(112, 22); d.logBtn:SetText(T("Set basis"))
d.logBtn:SetPoint("TOPLEFT", d, "TOPLEFT", RX + R_W - 112, -38)
RegFont(d.logBtn:GetFontString(), 12, "")

-- right column: every invitee (name | avg log | status)
Label(T("|cffffd100Name|r"), RX + 6, -80)
local hdr2 = FS(dui, 13, "CENTER"); hdr2:SetPoint("TOPLEFT", RX + 198, -80); hdr2:SetWidth(70); hdr2:SetText(T("|cffffd100Avg log|r"))
local hdr3 = FS(dui, 13, "RIGHT");  hdr3:SetPoint("TOPLEFT", RX + 262, -80); hdr3:SetWidth(80); hdr3:SetText(T("|cffffd100Status|r"))

local sf = CreateFrame("ScrollFrame", nil, d, "UIPanelScrollFrameTemplate")
sf:SetPoint("TOPLEFT", d, "TOPLEFT", RX, -100)
sf:SetPoint("BOTTOMRIGHT", d, "BOTTOMRIGHT", -34, 16)
d.content = CreateFrame("Frame", nil, sf)
d.content:SetSize(ROW_W, 10)
sf:SetScrollChild(d.content)
d.rows = {}

-- calendar API wrapper (reports missing functions or errors in chat)
local function Cal(fname, ...)
    local fn = C_Calendar[fname]
    if not fn then Say(T("Not supported by this client: ") .. fname); return false end
    local ok, err = pcall(fn, ...)
    if not ok then Say(T("Error: ") .. tostring(err)); return false end
    return true
end
d.Cal = Cal

-- the calendar handles one action at a time → wait for the previous one before running the next
local CalQ = {}
function CalQ.Busy(needInvite)
    if C_Calendar.IsActionPending and C_Calendar.IsActionPending() then return true end
    if needInvite and C_Calendar.CanSendInvite and not C_Calendar.CanSendInvite() then return true end
    return false
end
function CalQ.WaitIdle(cb, needInvite)
    local waited = 0
    local function poll()
        if CalQ.Busy(needInvite) and waited < 12 then
            waited = waited + 0.4
            C_Timer.After(0.4, poll)
        else
            cb()
        end
    end
    poll()
end
-- steps = { { fn = function, invite = true/false, delay = seconds }, ... }
function CalQ.Run(steps, onDone)
    local i = 0
    local function nextStep()
        i = i + 1
        local st = steps[i]
        if not st then if onDone then onDone() end return end
        CalQ.WaitIdle(function()
            st.fn()
            C_Timer.After(st.delay or 0.7, nextStep)
        end, st.invite)
    end
    nextStep()
end

local RenderDetail -- forward declaration

local function RenderSoon() C_Timer.After(0.5, function() if d:IsShown() and not d.stored then RenderDetail() end end) end

-- row menu for moderators
local menu = CreateFrame("Frame", nil, UIParent)
menu:SetFrameStrata("FULLSCREEN_DIALOG"); menu:SetSize(190, 10); menu:Hide()
menu:SetClampedToScreen(true)
menu.bg = menu:CreateTexture(nil, "BACKGROUND"); menu.bg:SetAllPoints(); menu.bg:SetColorTexture(0.05, 0.05, 0.09, 0.98)
menu.items = {}
local catcher = CreateFrame("Button", nil, UIParent)
catcher:SetAllPoints(UIParent); catcher:SetFrameStrata("FULLSCREEN"); catcher:Hide()
catcher:SetScript("OnClick", function() menu:Hide(); catcher:Hide() end)

local function ShowMenu(anchor, items, width)
    local mw = width or 190
    menu:SetWidth(mw)
    for i, it in ipairs(items) do
        local b = menu.items[i]
        if not b then
            b = CreateFrame("Button", nil, menu)
            b:SetPoint("TOPLEFT", menu, "TOPLEFT", 4, -4 - (i - 1) * 26)
            b:SetHighlightTexture(WHITE); b:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.18)
            b.text = FS(b, 14, "LEFT"); b.text:SetPoint("LEFT", 8, 0); b.text:SetWordWrap(false)
            b:SetScript("OnClick", function(self) menu:Hide(); catcher:Hide(); if self.fn then self.fn() end end)
            menu.items[i] = b
        end
        b:SetSize(mw - 8, 26); b.text:SetWidth(mw - 24)
        b.text:SetText(it.text); b.fn = it.fn; b:Show()
    end
    for i = #items + 1, #menu.items do menu.items[i]:Hide() end
    menu:SetHeight(#items * 26 + 8)
    menu:ClearAllPoints(); menu:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 6, 0)
    catcher:Show(); menu:Show()
end

local function RowMenu(row)
    local inv = row.inv
    if not inv or not canEdit then return end
    local items = {
        { text = Paint(T("Confirm (counts as accepted)"), "accept"), fn = function() Cal("EventSetInviteStatus", inv.idx, 3); RenderSoon() end },
        { text = Paint(T("Standby"), "tentative"),          fn = function() Cal("EventSetInviteStatus", inv.idx, 5); RenderSoon() end },
        { text = Paint(T("Out (counts as declined)"), "decline"), fn = function() Cal("EventSetInviteStatus", inv.idx, 4); RenderSoon() end },
    }
    if inv.mod ~= "CREATOR" then
        if inv.mod == "MODERATOR" then
            items[#items + 1] = { text = T("Remove moderator"), fn = function() Cal("EventClearModerator", inv.idx); RenderSoon() end }
        else
            items[#items + 1] = { text = T("Make moderator"), fn = function() Cal("EventSetModerator", inv.idx); RenderSoon() end }
        end
        items[#items + 1] = { text = T("|cffff5f5fRemove invite|r"), fn = function() Cal("EventRemoveInvite", inv.idx); RenderSoon() end }
    end
    ShowMenu(row, items)
end

local function GetRow(i)
    local r = d.rows[i]
    if r then return r end
    r = CreateFrame("Button", nil, d.content)
    r:SetSize(ROW_W, ROW_H)
    r:SetPoint("TOPLEFT", d.content, "TOPLEFT", 0, -(i - 1) * ROW_H)
    r.bg = r:CreateTexture(nil, "BACKGROUND"); r.bg:SetAllPoints()
    if i % 2 == 0 then r.bg:SetColorTexture(1, 1, 1, 0.06) else r.bg:SetColorTexture(1, 1, 1, 0.0) end
    r:SetHighlightTexture(WHITE); r:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.15)
    r.hbg = r:CreateTexture(nil, "BACKGROUND", nil, 1); r.hbg:SetAllPoints(); r.hbg:Hide() -- role header band
    r.name = FS(r, 14, "LEFT");    r.name:SetPoint("LEFT", 6, 0);    r.name:SetWidth(190); r.name:SetWordWrap(false)
    r.score = FS(r, 14, "CENTER"); r.score:SetPoint("LEFT", 198, 0); r.score:SetWidth(70)
    r.status = FS(r, 14, "RIGHT"); r.status:SetPoint("LEFT", 262, 0); r.status:SetWidth(80)
    r:SetScript("OnClick", function(self) RowMenu(self) end)
    d.rows[i] = r
    return r
end

local function MaxDetailHeight()
    local h = UIParent:GetHeight() or 900
    return h * 0.97 / (f:GetScale() or 1)
end

local function ShortName(full)
    local n, r = string.match(full or "", "^(.-)%-(.+)$")
    if not n then return full or "?" end
    local mine = (GetNormalizedRealmName and GetNormalizedRealmName()) or GetRealmName()
    if r == mine then return n end
    return full
end

-- fill the detail window. data: { key, title, t, meta, desc, creator, list, canEdit, live, locked, ctype, savedAt, chars }
local function FillDetail(data)
    local t, meta = data.t, data.meta
    d.curKey = data.key
    d.stored = not data.live

    local idx, manual = LG.Diff(data.key, meta, data.title)
    local diff = idx and DIFFICULTY[idx]
    local nameText = data.title or ""
    d.name:SetText(diff and string.format("|cff%02x%02x%02x%s|r", Byte(diff.color[1]), Byte(diff.color[2]), Byte(diff.color[3]), nameText) or nameText)
    local lt = t and f.LocalTimeText(t.year, t.month, t.monthDay, t.hour, t.minute)
    d.when:SetText(t and (string.format(T("%d-%02d-%02d  %02d:%02d"), t.year, t.month, t.monthDay, t.hour, t.minute)
        .. (lt and ("  |cff9a9aa8" .. T("(realm) · your time ") .. lt .. "|r") or "")) or "")
    if meta and meta.label then
        d.kind:SetText((TYPE_NAMES[meta.etype] or "") .. " - " .. meta.label)
    else
        d.kind:SetText("")
    end
    d.creator:SetText(data.creator and (T("Created by: ") .. data.creator) or "")
    d.lockBadge:SetText(data.locked and T("|cffffd100[Locked]|r |cffddddddResponses can't be changed|r") or "")
    d.warnBadge:SetText(data.overlapText or "")

    -- event description (leaving edit mode when another event is shown)
    local desc = data.desc
    d.descText = desc
    if d.descKey ~= data.key then d.descKey = data.key; d.StopDescEdit() end
    if not desc or desc == "" then
        d.desc:SetText(T("|cff777777(No description)|r"))
    else
        d.desc:SetText(desc)
    end
    descChild:SetHeight(math.max((d.desc:GetStringHeight() or 0) + 8, 80))

    -- private note: don't overwrite what is being typed while the same event is shown
    if d.memoKey ~= data.key then
        d.memoKey = data.key
        d.memoBox:SetText(data.key and DB.memos[data.key] or "")
    end

    canEdit = data.live and data.canEdit and true or false
    d.descEditBtn:SetShown(canEdit)
    if not canEdit then d.StopDescEdit() end
    local list = data.list
    table.sort(list, function(a, b)
        local pa, pb = PRIORITY[a.status] or 9, PRIORITY[b.status] or 9
        if pa ~= pb then return pa < pb end
        return a.name < b.name
    end)

    d.curList, d.curMeta, d.curTitle = list, meta, data.title
    -- totals: count per response, per class (accepted), log average overall/per role
    local cnt = { accept = 0, decline = 0, tentative = 0, pending = 0 }
    local classCount = {}
    local S = Scores()
    local wd = diff and diff.wcl
    -- which raid the scores use: the manual basis if set, otherwise the event location
    local ov = LG.Ov(data.key)
    local zoneId, zoneName = LG.ZoneId((ov and ov.label) or (meta and meta.label))
    local logN, logSum, mixed = 0, 0, nil
    local roles = { T = { 0, 0 }, H = { 0, 0 }, D = { 0, 0 } }
    for _, p in ipairs(list) do
        local k = Kind(p.status)
        cnt[k] = cnt[k] + 1
        if k == "accept" then
            if p.class then classCount[p.class] = (classCount[p.class] or 0) + 1 end
            local sc = S and S[p.full]
            local e, usedZone, isOther = LG.Score(sc, wd, zoneId)
            p.score, p.other = e, isOther
            if e and e.b then
                if isOther then mixed = (LG.Zones() or {})[usedZone] or mixed end
                logN, logSum = logN + 1, logSum + e.b
                local r = roles[sc.r]
                if r then r[1], r[2] = r[1] + 1, r[2] + e.b end
            end
        else
            local sc = S and S[p.full]
            local e, usedZone, isOther = LG.Score(sc, wd, zoneId)
            p.score, p.other = e, isOther
        end
    end

    d.sumStatus:SetText(string.format(T("%s %d  %s %d  %s %d  |cffc9cdd8No reply %d|r  (%d)"),
        Paint(T("Accepted"), "accept"), cnt.accept, Paint(T("Tentative"), "tentative"), cnt.tentative,
        Paint(T("Declined"), "decline"), cnt.decline, cnt.pending, #list))

    -- target size: mythic 20, heroic/normal 30
    local target = diff and diff.size
    if target then
        local short = target - cnt.accept
        local tail
        if short > 0 then tail = T("|cffff5f5fShort ") .. short .. T("|r")
        elseif short < 0 then tail = T("|cffff9f1aOver ") .. (-short) .. T("|r")
        else tail = T("|cff4ee88aFull|r") end
        d.sumTarget:SetText(string.format(T("Target %d (%s)  Accepted %d  %s"), target, diff.name, cnt.accept, tail))
    else
        d.sumTarget:SetText("")
    end

    if not S then
        d.sumLog:SetText(T("|cff999999No log data (WarbandCalendarData.lua)|r"))
    elseif not wd then
        d.sumLog:SetText(T("|cff999999Unknown difficulty, so the log average can't be calculated|r"))
    else
        d.sumLog:SetText(string.format(T("%s avg %s  ·  logs %d/%d"), diff.name, logN > 0 and ParseText(logSum / logN) or "|cff777777-|r", logN, cnt.accept))
    end

    -- log score basis (raid + difficulty) and warnings when the raid leader wrote something else
    do
        local base = (ov and ov.label) or (meta and meta.label)
        local shown = zoneName or LG.RaidBase(base)
        if shown == "" then shown = nil end
        local txt
        if not S then
            txt = T("|cff999999Log basis: download score data first|r")
        else
            txt = T("Log basis: ") .. (shown or T("|cff999999Unknown raid|r"))
                .. (diff and ("  " .. string.format("|cff%02x%02x%02x%s|r",
                    Byte(diff.color[1]), Byte(diff.color[2]), Byte(diff.color[3]), diff.name)) or "")
                .. (manual and T("  |cffffd100(manual)|r") or "")
        end
        local warns = {}
        local da, db = LG.DiffConflict(meta, data.title)
        if da and db and not manual then
            warns[#warns + 1] = string.format(T("Difficulty mismatch · location %s / title %s"), DIFFICULTY[da].name, DIFFICULTY[db].name)
        end
        local ra, rb = LG.RaidConflict(meta, data.title)
        if ra and rb and not manual then
            warns[#warns + 1] = string.format(T("Raid mismatch · location %s / title %s"), ra, rb)
        end
        if mixed and not zoneId then
            warns[#warns + 1] = string.format(T("No scores for this raid, showing %s scores"), mixed)
        elseif mixed then
            warns[#warns + 1] = string.format(T("some %s scores"), mixed)
        end
        if #warns > 0 then txt = txt .. "\n|cffff9f1a! " .. table.concat(warns, " / ") .. "|r" end
        d.logBase:SetText(txt)
        d.logBtn:Show()
        d.logBtn:SetText(manual and T("Fix basis") or T("Set basis"))
    end

    local rp = {}
    for _, code in ipairs({ "T", "H", "D" }) do
        local r = roles[code]
        if r[1] > 0 then rp[#rp + 1] = string.format(T("%s ×%d  %s"), RoleText(code), r[1], ParseText(r[2] / r[1])) end
    end
    d.sumRole:SetText(#rp > 0 and table.concat(rp, "   ") or T("|cff777777Average by role: log data needed|r"))

    -- class icons: color + count for accepted classes, gray for missing ones (names in the tooltip)
    local classNames, missingN = {}, 0
    for _, p in ipairs(list) do
        if p.class and Kind(p.status) == "accept" then
            classNames[p.class] = classNames[p.class] or {}
            tinsert(classNames[p.class], ShortName(p.full or p.name))
        end
    end
    for _, b in ipairs(d.classIcons) do
        local n = classCount[b.class] or 0
        b.names = classNames[b.class]
        b.icon:SetDesaturated(n == 0)
        b.icon:SetAlpha(n == 0 and 0.3 or 1)
        b.count:SetText(n > 0 and tostring(n) or "")
        if n == 0 then missingN = missingN + 1 end
    end
    -- raids want at least one of every class → count the missing ones
    if diff then
        d.sumMissing:SetText(missingN > 0 and string.format(T("|cffff5f5fMissing classes %d|r"), missingN) or T("|cff4ee88aEvery class is covered|r"))
    else
        d.sumMissing:SetText("")
    end
    d.ApplyFold()

    -- invitee rows grouped by role like the phone page: Tank / Healer / DPS / Unknown role
    -- (role comes from log data; each group header shows accepted count and the accepted players' average)
    local show = {}
    for _, code in ipairs({ "T", "H", "D", "?" }) do
        local ps = {}
        for _, p in ipairs(list) do
            local sc = S and S[p.full]
            local rc = (sc and ROLE_NAMES[sc.r]) and sc.r or "?"
            if rc == code then ps[#ps + 1] = p end
        end
        if #ps > 0 then
            local acc, sum, n = 0, 0, 0
            for _, p in ipairs(ps) do
                if Kind(p.status) == "accept" then
                    acc = acc + 1
                    if p.score and p.score.b then sum = sum + p.score.b; n = n + 1 end
                end
            end
            show[#show + 1] = { hdr = code, acc = acc, all = #ps, avg = n > 0 and sum / n or nil }
            for _, p in ipairs(ps) do show[#show + 1] = { p = p } end
        end
    end
    d.content:SetHeight(math.max(#show * ROW_H, 1))
    for i = 1, math.max(#show, #d.rows) do
        local it = show[i]
        if it then
            local row = GetRow(i)
            if it.hdr then
                local hex = ROLE_HEX[it.hdr] or "9a9aa6"
                row.inv = nil
                row.hbg:SetColorTexture(tonumber(hex:sub(1, 2), 16) / 255, tonumber(hex:sub(3, 4), 16) / 255, tonumber(hex:sub(5, 6), 16) / 255, 0.16)
                row.hbg:Show()
                row.name:SetText("|cff" .. hex .. (ROLE_NAMES[it.hdr] or T("Unknown role")) .. "|r  |cffc9cdd8"
                    .. string.format(T("%d accepted"), it.acc) .. (it.all > it.acc and string.format(T(" · of %d"), it.all) or "") .. "|r")
                row.score:SetText(it.avg and ParseText(it.avg) or "")
                row.status:SetText(it.avg and T("|cffc9cdd8avg|r") or "")
            else
                local p = it.p
                local e = p.score
                row.hbg:Hide()
                row.inv = p
                row.name:SetText("  " .. ColoredName(ShortName(p.name), p.class)
                    .. ((p.mod == "MODERATOR" or p.mod == "CREATOR") and " |cffffd100★|r" or ""))
                -- players shown with another raid's score are marked with *
                row.score:SetText(ParseText(e and e.b) .. ((e and p.other) and "|cffff9f1a*|r" or ""))
                row.status:SetText(Paint(STATUS[p.status] or "?", Kind(p.status)))
            end
            row:Show()
        elseif d.rows[i] then
            d.rows[i].inv = nil; d.rows[i]:Hide()
        end
    end

    -- window height: grow to show everyone, scroll beyond the screen
    local need = 100 + #show * ROW_H + 24
    d:SetHeight(math.max(718, math.min(need, MaxDetailHeight())))

    -- response/manage buttons only for the logged-in character's live event
    d.accept:SetShown(data.live)
    d.decline:SetShown(data.live)
    d.tent:SetShown(data.live and data.ctype == "PLAYER")
    for _, w in ipairs(d.mgr) do w:SetShown(canEdit) end
    -- delete (creator) or leave (invitee): the event stays for everyone else when you are not its creator
    d.canRemove = false
    if data.live and currentLive then
        local okc, c = pcall(C_Calendar.ContextMenuEventCanRemove, 0, currentLive.day, currentLive.index)
        d.canRemove = okc and c and true or false
    end
    d.delete:SetText(d.canRemove and T("|cffff5f5fDelete event|r") or T("|cffff5f5fLeave event|r"))
    d.delete:SetShown(data.live and (canEdit or not d.canRemove) and true or false)
    if d.presetSave then
        d.presetSave:SetShown(#list > 0)
        d.presetInv:SetShown(canEdit and data.live and true or false)
        PR.UpdateGroupButton()
    end
    d.lock:SetText(data.locked and T("Unlock") or T("Lock"))

    if data.live then
        d.note:SetText("")
    else
        local lines = { T("|cffff9f1aSaved snapshot.|r Log in on that character to respond or manage:") }
        local chars = {}
        for _, c in ipairs(data.chars or {}) do chars[#chars + 1] = c end
        table.sort(chars, function(x, y) return (x.name or "") < (y.name or "") end)
        for _, c in ipairs(chars) do
            lines[#lines + 1] = "    ●  " .. ColoredName(c.name, c.class) .. "   " .. Paint(STATUS[c.status] or "?", Kind(c.status))
        end
        if data.savedAt then lines[#lines + 1] = T("|cff999999Last synced ") .. date("%m/%d %H:%M", data.savedAt) .. "|r" end
        SetFS(d.note, 13, "OUTLINE")
        d.note:SetHeight(#lines * 18 + 6)
        d.note:SetText(table.concat(lines, "\n"))
        local needH = 530 + #lines * 18 + 34 -- grow the window so every character fits
        if needH > d:GetHeight() then d:SetHeight(needH) end
    end
end

-- fill from the logged-in character's live event
function RenderDetail()
    local ok, info = pcall(C_Calendar.GetEventInfo)
    if not ok or not info then return end
    local t = info.time
    local key = t and EventKey(DateKey(t.year, t.month, t.monthDay), t.hour, t.minute, info.title, currentEv and currentEv.eventID)
    local meta = CacheEventInfo(info, key)
    CaptureRoster(key)

    local list = {}
    for i = 1, C_Calendar.GetNumInvites() do
        local inv = C_Calendar.EventGetInvite(i)
        if inv and inv.name then
            list[#list + 1] = { idx = i, name = inv.name, full = FullName(inv.name), class = inv.classFilename,
                                status = inv.inviteStatus, mod = inv.modStatus }
        end
    end
    local okE, ce = pcall(C_Calendar.EventCanEdit)
    FillDetail({ key = key, title = info.title, t = t, meta = meta, desc = info.description, creator = info.creator,
                 list = list, canEdit = okE and ce, live = true, locked = info.isLocked,
                 overlapText = t and OverlapText(t.year, t.month, t.monthDay, t.hour, t.minute, key) or "",
                 ctype = currentEv and currentEv.calendarType })
end

-- another character's event: fill from what was saved on that character
local function RenderStored(ev)
    local y, m, dd = string.match(ev.key, "^(%d+)-(%d+)-(%d+)")
    local meta = DB.info[ev.key]
    local r = DB.roster[ev.key]
    local list = {}
    if r then
        for i, p in ipairs(r.list) do
            list[#list + 1] = { idx = i, name = p.n, full = p.n, class = p.c, status = p.s, mod = p.m }
        end
    end
    FillDetail({ key = ev.key, title = ev.title,
                 t = { year = tonumber(y), month = tonumber(m), monthDay = tonumber(dd), hour = ev.hour, minute = ev.minute },
                 meta = meta, desc = meta and meta.desc, creator = meta and meta.creator,
                 list = list, canEdit = false, live = false, savedAt = r and r.updated, chars = ev.chars,
                 locked = (meta and meta.locked) or ev.locked,
                 overlapText = OverlapText(tonumber(y), tonumber(m), tonumber(dd), ev.hour, ev.minute, ev.key) })
end

---------------------------------------------------------------------
-- responses (accept/tentative/decline) + management
---------------------------------------------------------------------
local function ApplyMyStatus(ev, status)
    local t = ev.startTime
    local dk = DateKey(t.year, t.month, t.monthDay)
    local key = EventKey(dk, t.hour, t.minute, ev.title or "", ev.eventID)
    PENDING[key] = { status = status, expires = GetTime() + 15 }
    local me = DB.chars[MyKey()]
    if me and me.events[dk] then
        for _, e in ipairs(me.events[dk]) do
            if e.hour == t.hour and e.minute == t.minute and e.title == (ev.title or "") then e.status = status end
        end
    end
    local r = DB.roster[key]
    if r then
        local fn = FullName(UnitName("player"))
        for _, p in ipairs(r.list) do if p.n == fn then p.s = status end end
    end
end

local function Respond(kind)
    if not currentEv then Say(T("Open an event first.")); return end
    -- preload the Blizzard calendar UI (without showing it): some calendar APIs only respond with it loaded
    if Calendar_LoadUI and not CalendarFrame then pcall(Calendar_LoadUI) end
    local ct = currentEv.calendarType
    local fname, newStatus
    if kind == "accept" then
        if ct == "PLAYER" then fname, newStatus = "EventAvailable", 1 else fname, newStatus = "EventSignUp", 6 end
    elseif kind == "tentative" then
        fname, newStatus = "EventTentative", 8
    else
        fname, newStatus = "EventDecline", 2
    end
    if not Cal(fname) then return end

    ApplyMyStatus(currentEv, newStatus) -- show it right away, before the server answers
    if f:IsShown() then Refresh() end
    local live = currentLive
    C_Timer.After(0.7, function()
        if d:IsShown() and not d.stored then RenderDetail() end
    end)
    C_Timer.After(2.0, function()
        local cur = live and C_Calendar.GetDayEvent(0, live.day, live.index)
        if cur and cur.inviteStatus ~= newStatus then
            Say(T("The server doesn't seem to have your response yet. Check the status in the game calendar."))
        end
    end)
end

local function MakeBtn(label, x, w, onClick, bottom)
    local b = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
    b:SetSize(w, 30); b:SetText(label)
    b:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", x, bottom or 14)
    b:SetScript("OnClick", onClick)
    return b
end

d.accept = MakeBtn(Paint(T("Accepted"), "accept"), 16, 116, function() Respond("accept") end)
d.tent = MakeBtn(Paint(T("Tentative"), "tentative"), 140, 116, function() Respond("tentative") end)
d.decline = MakeBtn(Paint(T("Declined"), "decline"), 264, 116, function() Respond("decline") end)

-- management row: invite by name / lock / delete
d.mgr = {}
local eb = CreateFrame("EditBox", nil, d, "InputBoxTemplate")
eb:SetSize(104, 26); eb:SetAutoFocus(false); eb:SetMaxLetters(48)
eb:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 24, 54)
d.mgr[#d.mgr + 1] = eb

local function DoInvite()
    local names = d.ParseNames(eb:GetText())
    if #names == 0 then return end
    eb:SetText("")
    d.InviteNames(names)
end
eb:SetScript("OnEnterPressed", function(self) DoInvite(); self:ClearFocus() end)

d.invite = MakeBtn(T("Invite"), 132, 56, DoInvite, 52); d.mgr[#d.mgr + 1] = d.invite
d.lock = MakeBtn(T("Lock"), 192, 80, function() d.ToggleLock() end, 52); d.mgr[#d.mgr + 1] = d.lock
d.delete = MakeBtn(T("|cffff5f5fDelete event|r"), 276, 104, function()
    StaticPopup_Show(d.canRemove and "WARBANDCAL_DELETE" or "WARBANDCAL_LEAVE", (currentEv and currentEv.title) or "")
end, 52); d.mgr[#d.mgr + 1] = d.delete

d.edit = MakeBtn(T("Edit event"), 16, 96, function() d.OpenEditor("edit") end, 88)
d.mgr[#d.mgr + 1] = d.edit
local wlabel = FS(dui, 13, "LEFT")
wlabel:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 124, 97); wlabel:SetText(T("Repeat weekly:"))
d.mgr[#d.mgr + 1] = wlabel
d.weeks = CreateFrame("EditBox", nil, d, "InputBoxTemplate")
d.weeks:SetSize(34, 24); d.weeks:SetAutoFocus(false); d.weeks:SetNumeric(true); d.weeks:SetMaxLetters(2)
d.weeks:SetText("4"); d.weeks:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 200, 91)
RegFont(d.weeks, 13, "")
d.mgr[#d.mgr + 1] = d.weeks
local wlabel2 = FS(dui, 13, "LEFT")
wlabel2:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 238, 97); wlabel2:SetText(T("weeks"))
d.mgr[#d.mgr + 1] = wlabel2
d.copy = MakeBtn(T("Copy weekly"), 262, 100, function() d.AskCopy() end, 88)
d.mgr[#d.mgr + 1] = d.copy

StaticPopupDialogs["WARBANDCAL_DELETE"] = {
    text = T("Delete this event?\n%s"),
    button1 = T("Delete"), button2 = T("Cancel"),
    OnAccept = function()
        d.DeleteCurrent()
    end,
    timeout = 0, whileDead = true, hideOnEscape = true,
}

StaticPopupDialogs["WARBANDCAL_LEAVE"] = {
    text = T("Leave this event?\n%s\n\nIt is removed from your calendar only. The event stays for everyone else."),
    button1 = T("Leave"), button2 = T("Cancel"),
    OnAccept = function()
        d.DeleteCurrent()
    end,
    timeout = 0, whileDead = true, hideOnEscape = true,
}

for _, w in ipairs(d.mgr) do w:Hide() end

function OpenDetail(ev)
    if not selDay then return end
    busy, queue, queued = nil, {}, {} -- stop the background fill-in when the user opens something
    menu:Hide(); catcher:Hide()
    -- find the same event in the logged-in character's live calendar
    for i = 1, C_Calendar.GetNumDayEvents(0, selDay) do
        local live = C_Calendar.GetDayEvent(0, selDay, i)
        if live and ALLOWED[live.calendarType] and live.startTime
            and live.title == ev.title
            and live.startTime.hour == ev.hour and live.startTime.minute == ev.minute
            and (not ev.id or not live.eventID or live.eventID == ev.id) then
            currentEv = live
            currentLive = { day = selDay, index = i }
            d.stored = false
            C_Calendar.OpenEvent(0, selDay, i)
            d:Show()
            return
        end
    end
    -- event not on this character → show what was saved on another character
    currentEv, currentLive = nil, nil
    RenderStored(ev)
    d:Show()
end

---------------------------------------------------------------------
-- Background fill-in: open unknown raid/dungeon events one by one to read difficulty and invitees
---------------------------------------------------------------------
local function NextSoon() C_Timer.After(0.4, ProcessQueue) end

function ProcessQueue()
    if busy or not DB or d:IsShown() then return end
    local item = table.remove(queue, 1)
    if not item then return end
    queued[item.key] = nil
    tries[item.key] = (tries[item.key] or 0) + 1

    -- skip if the month or the list changed meanwhile
    local mi = C_Calendar.GetMonthInfo(item.offset)
    local ev = mi and C_Calendar.GetDayEvent(item.offset, item.day, item.index)
    if not ev or not ev.startTime
        or EventKey(DateKey(mi.year, mi.month, item.day), ev.startTime.hour, ev.startTime.minute, ev.title or "", ev.eventID) ~= item.key then
        return ProcessQueue()
    end

    busy = item
    C_Calendar.OpenEvent(item.offset, item.day, item.index)
    C_Timer.After(4, function()
        if busy == item then busy = nil; ProcessQueue() end -- no answer → move on
    end)
end

local function FinishEnrich()
    local item = busy
    CacheEventInfo(C_Calendar.GetEventInfo(), item.key)
    -- the invite list arrives a little after the event opens, so wait briefly before reading
    C_Timer.After(1.0, function()
        if busy ~= item then return end
        CaptureRoster(item.key)
        busy = nil
        C_Calendar.CloseEvent()
        if f:IsShown() then Refresh() end
        NextSoon()
    end)
end

---------------------------------------------------------------------
-- Minimap button (drag to move, left-click: open/close, right-click: refresh)
---------------------------------------------------------------------
local atan2 = math.atan2 or function(y, x) return math.atan(y, x) end
local mm = CreateFrame("Button", "WarbandCalendarMinimapButton", Minimap)
mm:SetSize(32, 32)
mm:SetFrameStrata("MEDIUM"); mm:SetFrameLevel(8)
mm:RegisterForClicks("LeftButtonUp", "RightButtonUp")
mm:RegisterForDrag("LeftButton")
mm.cal = MakeCalIcon(mm, 22)
mm.cal:SetPoint("CENTER", 0, 1)
local function UpdateMinimapDay() -- show today's date (server time) on the icon
    local now = C_DateAndTime.GetCurrentCalendarTime()
    if now then mm.cal:SetDay(now.monthDay) end
end
mm.border = mm:CreateTexture(nil, "OVERLAY")
mm.border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
mm.border:SetSize(54, 54); mm.border:SetPoint("TOPLEFT")
mm:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")

local function PlaceMinimapButton()
    if not DB then return end
    mm:SetShown(not DB.settings.mmHide)
    local a = math.rad(DB.settings.mmAngle or 215)
    local r = (Minimap:GetWidth() or 140) / 2 + 5
    mm:ClearAllPoints()
    mm:SetPoint("CENTER", Minimap, "CENTER", math.cos(a) * r, math.sin(a) * r)
end

mm:SetScript("OnDragStart", function(self)
    self:SetScript("OnUpdate", function()
        local mx, my = Minimap:GetCenter()
        local px, py = GetCursorPosition()
        local s = Minimap:GetEffectiveScale()
        DB.settings.mmAngle = math.deg(atan2(py / s - my, px / s - mx))
        PlaceMinimapButton()
    end)
end)
mm:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
mm:SetScript("OnClick", function(self, button)
    if button == "RightButton" then
        if IsShiftKeyDown() then ToggleSettings(); return end
        C_Calendar.OpenCalendar()
        if DB then pcall(Snapshot) end
        if f:IsShown() then Refresh() end
    else
        f:SetShown(not f:IsShown())
    end
end)
mm:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine(T("Warband Calendar"))
    GameTooltip:AddLine(T("Left-click: open/close calendar"), 1, 1, 1)
    GameTooltip:AddLine(T("Right-click: refresh"), 1, 1, 1)
    GameTooltip:AddLine(T("Shift+right-click: settings"), 1, 1, 1)
    GameTooltip:AddLine(T("Drag: move"), 1, 1, 1)
    GameTooltip:Show()
end)
mm:SetScript("OnLeave", function() GameTooltip:Hide() end)

---------------------------------------------------------------------
-- Create / edit / delete / invite / weekly copy
-- · new event: 'New event' button at the top right, double-click a day, /wcal new
-- · after creating/editing, the event's details open automatically
-- ※ the calendar handles one action at a time, so multiple actions are sent in turn, waiting for each to finish.
---------------------------------------------------------------------
local function BuildEditor()
    local EVTYPES = { [0] = T("Raid"), [1] = T("Dungeon"), [2] = "PvP", [3] = T("Meeting"), [4] = T("Other") }
    local DIFF_FILTERS = {
        { name = T("All"), ids = nil },
        { name = T("Mythic"), ids = { [16] = true, [23] = true, [8] = true } },
        { name = T("Heroic"), ids = { [15] = true, [2] = true } },
        { name = T("Normal"), ids = { [14] = true, [1] = true } },
    }
    local E = CreateFrame("Frame", "WarbandCalendarEditor", UIParent, "BasicFrameTemplateWithInset")
    E:SetSize(560, 700)
    E:SetPoint("CENTER", 0, 10)
    E:SetFrameStrata("DIALOG")
    E:SetMovable(true); E:EnableMouse(true); E:SetClampedToScreen(true)
    E:RegisterForDrag("LeftButton")
    E:SetScript("OnDragStart", E.StartMoving)
    E:SetScript("OnDragStop", E.StopMovingOrSizing)
    E:Hide()
    if E.SetTitle then E:SetTitle(T("Create / edit event")) elseif E.TitleText then E.TitleText:SetText(T("Create / edit event")) end
    tinsert(UISpecialFrames, "WarbandCalendarEditor")
    if E.Inset then E.Inset:Hide() end
    local bgf = CreateFrame("Frame", nil, E)
    bgf:SetPoint("TOPLEFT", E, "TOPLEFT", 6, -26); bgf:SetPoint("BOTTOMRIGHT", E, "BOTTOMRIGHT", -6, 6)
    local bgt = bgf:CreateTexture(nil, "BACKGROUND")
    bgt:SetAllPoints()
    local eui = CreateFrame("Frame", nil, E)
    eui:SetAllPoints()

    local function Label(text, x, y, size)
        local fs = FS(eui, size or 13, "LEFT")
        fs:SetPoint("TOPLEFT", E, "TOPLEFT", x, y); fs:SetText(text)
        return fs
    end
    local function Edit(x, y, w, numeric, maxLetters)
        local eb = CreateFrame("EditBox", nil, E, "InputBoxTemplate")
        eb:SetAutoFocus(false); eb:SetSize(w, 24); eb:SetPoint("TOPLEFT", E, "TOPLEFT", x + 6, y)
        if numeric then eb:SetNumeric(true) end
        if maxLetters then eb:SetMaxLetters(maxLetters) end
        RegFont(eb, 13, "")
        eb:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
        return eb
    end
    local function Btn(text, x, y, w, onClick)
        local b = CreateFrame("Button", nil, E, "UIPanelButtonTemplate")
        b:SetSize(w, 26); b:SetPoint("TOPLEFT", E, "TOPLEFT", x, y)
        b:SetText(text); b:SetScript("OnClick", onClick)
        RegFont(b:GetFontString(), 13, "")
        return b
    end

    Label(T("Title"), 24, -44)
    local titleEB = Edit(24, -64, 490, false, 60)
    Label(T("Date (year / month / day)"), 24, -104)
    local yEB, moEB, dEB = Edit(24, -124, 64, true, 4), Edit(100, -124, 40, true, 2), Edit(152, -124, 40, true, 2)
    Label(T("Time (24h, hour : minute)"), 290, -104)
    local hEB, miEB = Edit(290, -124, 40, true, 2), Edit(342, -124, 40, true, 2)

    -- type: buttons visible at a glance
    Label(T("Type"), 24, -166)
    local typeBtns = {}
    local mode, etype, filterIdx, expOnly, texAll, texSel, maxExp = "new", 0, 1, true, {}, nil, 0
    local Redraw -- forward declaration

    local function LoadTextures()
        texAll, maxExp = {}, 0
        if etype == 0 or etype == 1 then
            local ok, list = pcall(C_Calendar.EventGetTextures, etype)
            if ok and list then texAll = list end
        end
        for _, t in ipairs(texAll) do
            if (t.expansionLevel or 0) > maxExp then maxExp = t.expansionLevel end
        end
    end
    local function SetType(t)
        etype, filterIdx, expOnly, texSel = t, 1, true, nil
        LoadTextures()
        Redraw()
    end
    for t = 0, 4 do
        typeBtns[t] = Btn(EVTYPES[t], 24 + t * 102, -188, 96, function() SetType(t) end)
    end

    -- raid/dungeon: difficulty filter + current expansion toggle + pick from list
    local listLabel = Label(T("Raid / dungeon (click one in the list)"), 24, -226)
    local filterBtns = {}
    for i = 1, #DIFF_FILTERS do
        filterBtns[i] = Btn(DIFF_FILTERS[i].name, 24 + (i - 1) * 76, -248, 70, function() filterIdx = i; Redraw() end)
    end
    local expBtn = Btn("", 332, -248, 192, function() expOnly = not expOnly; Redraw() end)
    local lb = MakeListBox(E, 510, 6, 22)
    lb:SetPoint("TOPLEFT", E, "TOPLEFT", 24, -280)
    lb.onSelect = function(v) texSel = v; Redraw() end
    local emptyFS = FS(eui, 13, "CENTER")
    emptyFS:SetPoint("TOPLEFT", E, "TOPLEFT", 24, -330); emptyFS:SetWidth(510)
    emptyFS:SetText(T("|cff999999(Nothing matches. Try another difficulty filter or toggle 'Current expansion only'.)|r"))

    -- LFR entries aren't used for events, so leave them out
    local function IsLfr(t) return t.isLfr or t.difficultyId == 17 or t.difficultyId == 7 or t.difficultyId == 151 end

    -- shown as 'difficulty + raid name' (difficulty in quality color); drop a duplicate '(Mythic)' already in the name
    local function ItemText(t)
        local idx = DIFF_BY_ID[t.difficultyId]
        local dd = idx and DIFFICULTY[idx]
        local title = t.title or "?"
        if not dd then return title, 9, title end
        local a, b = string.find(title, "(" .. dd.name .. ")", 1, true)
        if a then title = string.gsub(string.sub(title, 1, a - 1) .. string.sub(title, b + 1), "%s+$", "") end
        return string.format("|cff%02x%02x%02x%s|r  %s", Byte(dd.color[1]), Byte(dd.color[2]), Byte(dd.color[3]), dd.name, title),
               idx, title
    end

    local function FilteredItems()
        local want = DIFF_FILTERS[filterIdx].ids
        local items = {}
        for i, t in ipairs(texAll) do
            if not IsLfr(t) and (not want or want[t.difficultyId]) and (not expOnly or (t.expansionLevel or 0) >= maxExp) then
                local text, rank, base = ItemText(t)
                items[#items + 1] = { text = text, value = i, exp = t.expansionLevel or 0, rank = rank, base = base }
            end
        end
        -- newest expansion → raid name → mythic, heroic, normal
        table.sort(items, function(a, b)
            if a.exp ~= b.exp then return a.exp > b.exp end
            if a.base ~= b.base then return a.base < b.base end
            return a.rank < b.rank
        end)
        return items
    end

    function Redraw()
        local raidLike = etype == 0 or etype == 1
        for t = 0, 4 do typeBtns[t]:SetText((t == etype and "|cffffd100● |r" or "") .. EVTYPES[t]) end
        listLabel:SetShown(raidLike); expBtn:SetShown(raidLike); lb:SetShown(raidLike)
        for i, b in ipairs(filterBtns) do
            b:SetShown(raidLike)
            b:SetText((i == filterIdx and "|cffffd100● |r" or "") .. DIFF_FILTERS[i].name)
        end
        expBtn:SetText(expOnly and T("Current expansion only: On") or T("Current expansion only: Off"))
        if raidLike then
            local items = FilteredItems()
            lb:SetItems(items, texSel)
            emptyFS:SetShown(#items == 0)
        else
            emptyFS:Hide()
        end
    end

    Label(T("Description"), 24, -428)
    local dbox = CreateFrame("Frame", nil, E)
    dbox:SetPoint("TOPLEFT", E, "TOPLEFT", 24, -448); dbox:SetSize(510, 84)
    local dt = dbox:CreateTexture(nil, "BACKGROUND")
    dt:SetAllPoints(); dt:SetColorTexture(1, 1, 1, 0.08)
    local descEB = CreateFrame("EditBox", nil, dbox)
    descEB:SetMultiLine(true); descEB:SetAutoFocus(false); descEB:SetMaxLetters(255)
    descEB:SetFont(FONT, 13, ""); RegFont(descEB, 13, "")
    descEB:SetPoint("TOPLEFT", dbox, "TOPLEFT", 6, -6); descEB:SetPoint("BOTTOMRIGHT", dbox, "BOTTOMRIGHT", -6, 6)
    descEB:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

    local inviteLabel = Label(T("Characters to invite (comma-separated · invited right after the event is created)"), 24, -540)
    local inviteEB = Edit(24, -562, 360, false, 400)
    local noteFS = FS(eui, 12, "LEFT", "")
    noteFS:SetPoint("TOPLEFT", E, "TOPLEFT", 24, -598); noteFS:SetSize(510, 40)
    noteFS:SetJustifyV("TOP"); noteFS:SetWordWrap(true)
    noteFS:SetTextColor(0.8, 0.8, 0.8)

    local function Trim(s) return (string.gsub(s or "", "^%s*(.-)%s*$", "%1")) end
    local function DaysIn(y, m) return tonumber(date("%d", time({ year = y, month = m + 1, day = 0, hour = 12 }))) end
    function d.ParseNames(text)
        local names = {}
        for nm in string.gmatch(text or "", "[^,;%s]+") do names[#names + 1] = nm end
        return names
    end

    -- re-read the calendar once the server has it
    local function Reload()
        for _, wait in ipairs({ 1.0, 3.0 }) do
            C_Timer.After(wait, function()
                C_Calendar.OpenCalendar()
                pcall(Snapshot)
                if f:IsShown() then Refresh() end
            end)
        end
    end

    -- open that event's details automatically (retry briefly until the calendar data arrives)
    local function GotoEvent(key, onOpen)
        local base = BaseKey(key)
        local y, m, dd = string.match(key, "^(%d+)-(%d+)-(%d+)")
        viewYear, viewMonth, selDay = tonumber(y), tonumber(m), tonumber(dd)
        f:Show()
        Refresh()
        local tries = 0
        local function attempt()
            tries = tries + 1
            pcall(Snapshot)
            Refresh()
            local found
            for _, ev in ipairs(GetDay(viewYear, viewMonth, selDay)) do
                if ev.key == key then found = ev; break end
                -- a new event's ID is unknown, so take the newest one with the same title and time
                if ev.base == base and (not found or (ev.id or 0) > (found.id or 0)) then found = ev end
            end
            if found then
                OpenDetail(found)
                if onOpen then C_Timer.After(0.8, onOpen) end
            elseif tries < 10 then
                C_Timer.After(1.0, attempt)
            else
                Say(T("Couldn't find the updated event. Refresh the calendar (right-click the minimap button)."))
            end
        end
        C_Timer.After(1.2, attempt)
    end
    d.GotoEvent = GotoEvent

    -- invite players one at a time (waiting for the calendar to finish each)
    function d.InviteNames(names)
        if #names == 0 then return end
        if not d:IsShown() or d.stored or not currentEv then
            Say(T("To invite, that event's detail window must be open."))
            return
        end
        if Calendar_LoadUI and not CalendarFrame then pcall(Calendar_LoadUI) end
        local steps = {}
        for _, nm in ipairs(names) do
            steps[#steps + 1] = { invite = true, delay = 0.8, fn = function() Cal("EventInvite", nm) end }
        end
        Say(#names .. T(" invite(s) will be sent one by one..."))
        CalQ.Run(steps, function()
            Say(T("All invites sent. (Already-invited players are skipped.)"))
            C_Timer.After(0.8, function() if d:IsShown() and not d.stored then RenderDetail() end end)
        end)
    end

    local confirmedOverlap = false
    local function Save()
        local title = Trim(titleEB:GetText())
        if title == "" then Say(T("Enter a title.")); return end
        local y, m, dd = tonumber(yEB:GetText()), tonumber(moEB:GetText()), tonumber(dEB:GetText())
        local h, mi = tonumber(hEB:GetText()), tonumber(miEB:GetText())
        if not (y and m and dd and h and mi) or m < 1 or m > 12 or dd < 1 or dd > DaysIn(y, m)
            or h < 0 or h > 23 or mi < 0 or mi > 59 then
            Say(T("Check the date and time. (month 1-12, day within the month, hour 0-23, minute 0-59)"))
            return
        end
        if (etype == 0 or etype == 1) and #texAll > 0 and not texSel then
            Say(T("Pick a location (difficulty) from the raid/dungeon list."))
            return
        end
        if mode == "edit" and (not d:IsShown() or d.stored) then
            Say(T("To edit, the event's detail window must be open."))
            return
        end
        -- ask first if another event already exists at that date and time
        if not confirmedOverlap then
            local clash = {}
            for _, e in ipairs(GetDay(y, m, dd)) do
                if e.hour == h and e.minute == mi and not (mode == "edit" and e.key == d.curKey) then
                    clash[#clash + 1] = DispTitle(e)
                end
            end
            if #clash > 0 then
                StaticPopup_Show("WARBANDCAL_OVERLAP", string.format("%02d:%02d", h, mi), table.concat(clash, ", "))
                return
            end
        end
        confirmedOverlap = false
        local oldKey = d.curKey
        local names = (mode == "new") and d.ParseNames(inviteEB:GetText()) or {}
        local ok = true
        if mode == "new" then
            if d:IsShown() then d:Hide() end -- close the open event so it isn't confused with this one
            ok = Cal("CreatePlayerEvent")
        end
        ok = ok and Cal("EventSetTitle", title) and Cal("EventSetDescription", descEB:GetText() or "")
            and Cal("EventSetDate", m, dd, y) and Cal("EventSetTime", h, mi) and Cal("EventSetType", etype)
        if ok and texSel then ok = Cal("EventSetTextureID", texSel) end
        if ok then
            if mode == "new" then ok = Cal("AddEvent") else ok = Cal("UpdateEvent") end
        end
        if not ok then
            Say(T("Couldn't save. WoW may have blocked the addon from saving events. Use 'Open in Blizzard calendar'."))
            return
        end
        if oldKey then DB.info[oldKey] = nil end -- location/difficulty may have changed, so read it again
        Say(mode == "new" and T("Event created. Opening its details in a moment.") or T("Event updated. Opening its details in a moment."))
        E:Hide()
        Reload()
        local newKey = EventKey(DateKey(y, m, dd), h, mi, title)
        GotoEvent(newKey, (#names > 0) and function() d.InviteNames(names) end or nil)
    end

    StaticPopupDialogs["WARBANDCAL_OVERLAP"] = {
        text = T("|cffff9f1aWarning|r  There is already an event at %s:\n%s\n\nSave anyway?"),
        button1 = T("Save"), button2 = T("Cancel"),
        OnAccept = function() confirmedOverlap = true; Save() end,
        timeout = 0, whileDead = true, hideOnEscape = true,
    }
    local saveBtn = Btn(T("Save"), 24, -644, 150, Save)
    Btn(T("Cancel"), 184, -644, 110, function() E:Hide() end)
    Btn(T("Open in Blizzard calendar"), 304, -644, 230, function()
        f.calBypass = true
        if ToggleCalendar then pcall(ToggleCalendar) else f.calBypass = false; Say(T("Can't open the Blizzard calendar.")) end
    end)

    -- load preset: fill the invite list (+ title, location, time, description depending on settings)
    local function ApplyPreset(p, all)
        local names = PR.InviteNames(p, all)
        inviteEB:SetText(table.concat(names, ", "))
        local t = p.tpl
        if t and PR.Opt("tpl") then
            if t.title and t.title ~= "" then titleEB:SetText(t.title) end
            if t.desc then descEB:SetText(t.desc) end
            if t.hour then hEB:SetText(string.format("%02d", t.hour)); miEB:SetText(string.format("%02d", t.minute or 0)) end
            if t.etype then
                etype, filterIdx, expOnly, texSel = t.etype, 1, true, nil
                LoadTextures()
                for i, tx in ipairs(texAll) do
                    if tx.title == t.label and (not t.diffId or tx.difficultyId == t.diffId) then
                        texSel = i
                        if (tx.expansionLevel or 0) < maxExp then expOnly = false end
                        break
                    end
                end
                Redraw()
            end
        end
        Say(string.format(T("Loaded preset '%s'. %d to invite%s"), p.name, #names,
            (t and PR.Opt("tpl")) and T(" · title/location/time filled in") or ""))
    end

    local importBtn
    importBtn = Btn(T("Load preset"), 394, -562, 140, function()
        local items = PR.MenuItems(ApplyPreset)
        items[#items + 1] = { text = T("|cffffd100Manage presets…|r"), fn = function() PR.OpenManager() end }
        ShowMenu(importBtn, items, 300)
    end)

    d.ed = { frame = E, title = titleEB, year = yEB, month = moEB, day = dEB, hour = hEB, minute = miEB,
             desc = descEB, typeBtns = typeBtns, filterBtns = filterBtns, expBtn = expBtn, list = lb,
             invite = inviteEB, import = importBtn, save = saveBtn }

    function d.OpenEditor(kind)
        local c = (DB and DB.settings.bg) or { 0.07, 0.07, 0.10, 0.97 }
        bgt:SetColorTexture(c[1], c[2], c[3], c[4] or 0.97)
        mode = kind
        local y, m, dd, h, mi
        inviteLabel:SetShown(kind == "new"); inviteEB:SetShown(kind == "new"); importBtn:SetShown(kind == "new")
        if kind == "edit" then
            local ok, info = pcall(C_Calendar.GetEventInfo)
            if not ok or not info or not d:IsShown() or d.stored then
                Say(T("Open the details of the event to edit first.")); return
            end
            titleEB:SetText(info.title or ""); descEB:SetText(info.description or "")
            local t = info.time or {}
            y, m, dd, h, mi = t.year, t.month, t.monthDay, t.hour, t.minute
            etype = info.eventType or 4
            filterIdx, texSel = 1, info.textureIndex
            LoadTextures()
            -- if the location is outside the current expansion, turn the filter off so it shows
            expOnly = true
            local tex = texSel and texAll[texSel]
            if tex and (tex.expansionLevel or 0) < maxExp then expOnly = false end
            noteFS:SetText(T("※ Editing an existing event. Invitees will see the changes. After saving you return to its details."))
        else
            titleEB:SetText(""); descEB:SetText(""); inviteEB:SetText("")
            local now = C_DateAndTime.GetCurrentCalendarTime()
            y, m, dd = viewYear or now.year, viewMonth or now.month, selDay or now.monthDay
            h, mi = 20, 0
            etype, filterIdx, expOnly, texSel = 0, 1, true, nil
            LoadTextures()
            noteFS:SetText(T("※ Creates a new event on this character. Past times aren't allowed. Its details open and invites go out automatically."))
        end
        yEB:SetText(tostring(y or "")); moEB:SetText(tostring(m or "")); dEB:SetText(tostring(dd or ""))
        hEB:SetText(tostring(h or "")); miEB:SetText(tostring(mi or ""))
        E:Show()
        Redraw()
    end

    -- lock/unlock: locking is an edit, so UpdateEvent (save) must follow Set/Clear
    function d.ToggleLock()
        local ok, info = pcall(C_Calendar.GetEventInfo)
        if not ok or not info or not d:IsShown() or d.stored then Say(T("Open the details of the event to lock first.")); return end
        local lock = not info.isLocked
        local key = d.curKey
        if lock then ok = Cal("EventSetLocked") else ok = Cal("EventClearLocked") end
        ok = ok and Cal("UpdateEvent")
        if not ok then
            Say(T("Couldn't change the lock. WoW may have blocked it. Change it in the Blizzard calendar."))
            return
        end
        Say(lock and T("Event locked. The display updates in a moment.") or T("Event unlocked. The display updates in a moment."))
        if key and DB.info[key] then DB.info[key].locked = lock or nil end
        for _, ch in pairs(DB.chars) do -- show it right away
            for dk, evs in pairs(ch.events) do
                for _, e in ipairs(evs) do
                    if EventKey(dk, e.hour, e.minute, e.title, e.id) == key then e.locked = lock or nil end
                end
            end
        end
        if f:IsShown() then Refresh() end
        Reload()
        if key then GotoEvent(key) end -- reopen to confirm the server value
    end

    -- delete: ContextMenuEventRemove for my own events, RemoveEvent for invites (removes it from my calendar only)
    function d.DeleteCurrent()
        if not currentLive or d.stored or not currentEv then Say(T("Open the details of the event to delete first.")); return end
        local key, live, t = d.curKey, currentLive, currentEv.startTime
        local can = false
        local okc, c = pcall(C_Calendar.ContextMenuEventCanRemove, 0, live.day, live.index)
        if okc then can = c and true or false end
        if not Cal("ContextMenuSelectEvent", 0, live.day, live.index) then return end
        local done
        if can then
            done = Cal("ContextMenuEventRemove")
        elseif C_Calendar.RemoveEvent then
            done = Cal("RemoveEvent")
        else
            done = Cal("ContextMenuInviteRemove")
        end
        if done and not can then Say(T("You left the event. It was removed from your calendar only; it stays for everyone else.")) end
        if not done then return end
        -- remove it from the screen and saved data right away (from every character's snapshot when the creator deletes it)
        if key then
            if can then DB.info[key] = nil; DB.roster[key] = nil; DB.memos[key] = nil end
            local dk = DateKey(t.year, t.month, t.monthDay)
            for ck, ch in pairs(DB.chars) do
                if can or ck == MyKey() then
                    local evs = ch.events[dk]
                    if evs then
                        for i = #evs, 1, -1 do
                            if evs[i].hour == t.hour and evs[i].minute == t.minute and evs[i].title == (currentEv.title or "") then
                                table.remove(evs, i)
                            end
                        end
                        if #evs == 0 then ch.events[dk] = nil end
                    end
                end
            end
        end
        if can then Say(T("Event deleted.")) end
        d:Hide()
        if f:IsShown() then Refresh() end
        Reload()
    end

    -- weekly copy: the calendar can't create events back to back, so each week waits for the previous one
    local copyState, pendingCopy = nil, nil
    local function WeekDate(start, k)
        local ts = time({ year = start.year, month = start.month, day = start.monthDay, hour = 12 }) + k * 7 * 86400
        return tonumber(date("%Y", ts)), tonumber(date("%m", ts)), tonumber(date("%d", ts))
    end
    local function PasteWeek(st, k, done)
        local ty, tm, td = WeekDate(st.start, k)
        local cur = C_Calendar.GetMonthInfo(0)
        if not cur then done(false); return end
        local off = (ty * 12 + tm) - (cur.year * 12 + cur.month)
        if off < -1 or off > 1 then done(nil); return end -- skip weeks too far from the viewed month
        local before = C_Calendar.GetNumDayEvents(off, td)
        if not Cal("ContextMenuEventPaste", off, td) then done(false); return end
        CalQ.WaitIdle(function()
            C_Timer.After(1.5, function()
                if C_Calendar.GetNumDayEvents(off, td) > before then done(true); return end
                C_Timer.After(2.5, function() done(C_Calendar.GetNumDayEvents(off, td) > before) end) -- check once more
            end)
        end)
    end
    local function RunCopy(st)
        if not Cal("ContextMenuSelectEvent", 0, st.live.day, st.live.index) then return end
        if not Cal("ContextMenuEventCopy") then return end
        local queue = st.todo
        st.todo, st.failed, st.skipped = {}, {}, 0
        local idx, firstOk = 0, nil
        local function step()
            idx = idx + 1
            local k = queue[idx]
            if not k then
                st.todo = st.failed
                local msg = string.format(T("Weekly copy finished: %d week(s) created"), st.done or 0)
                if #st.failed > 0 then
                    msg = msg .. string.format(T(", %d failed (week %s). Press 'Copy weekly' again to resume from the failed week."), #st.failed, table.concat(st.failed, ","))
                end
                if st.skipped > 0 then msg = msg .. string.format(T(" (skipped %d week(s) too far from the viewed month — move to that month and copy again)"), st.skipped) end
                Say(msg)
                Reload()
                if firstOk then
                    local ty, tm, td = WeekDate(st.start, firstOk)
                    GotoEvent(EventKey(DateKey(ty, tm, td), st.start.hour, st.start.minute, st.title))
                end
                return
            end
            Say(string.format(T("Weekly copy: week %d/%d..."), k, st.weeks))
            PasteWeek(st, k, function(res)
                if res == true then st.done = (st.done or 0) + 1; firstOk = firstOk or k
                elseif res == false then st.failed[#st.failed + 1] = k
                else st.skipped = st.skipped + 1 end
                C_Timer.After(0.8, step)
            end)
        end
        step()
    end
    StaticPopupDialogs["WARBANDCAL_COPY"] = {
        text = T("Copy '%s' every week for the next %s weeks, same weekday and time?\n(The copies are real events. The calendar handles one at a time, so this takes a moment.)"),
        button1 = T("Copy"), button2 = T("Cancel"),
        OnAccept = function()
            if not pendingCopy then return end
            local todo = {}
            for k = 1, pendingCopy.weeks do todo[k] = k end
            pendingCopy.todo, pendingCopy.failed, pendingCopy.done = todo, {}, 0
            copyState = pendingCopy
            RunCopy(copyState)
        end,
        timeout = 0, whileDead = true, hideOnEscape = true,
    }
    function d.AskCopy()
        if not currentEv or not currentLive or d.stored then Say(T("Open the details of the event to copy first.")); return end
        -- if weeks failed last time, resume without asking
        if copyState and copyState.key == d.curKey and #copyState.todo > 0 then
            copyState.live = { day = currentLive.day, index = currentLive.index }
            Say(string.format(T("Resuming: %d week(s) left to copy."), #copyState.todo))
            RunCopy(copyState)
            return
        end
        local n = math.max(1, math.min(tonumber(d.weeks:GetText()) or 4, 12))
        local t = currentEv.startTime
        pendingCopy = { key = d.curKey, weeks = n, title = currentEv.title or "", live = { day = currentLive.day, index = currentLive.index },
                        start = { year = t.year, month = t.month, monthDay = t.monthDay, hour = t.hour, minute = t.minute } }
        StaticPopup_Show("WARBANDCAL_COPY", currentEv.title or "", tostring(n))
    end

    -- ways to create an event: big button at the top right, double-click a day, /wcal new
    local nb = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
    nb:SetSize(118, 26); nb:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + PANEL_W - 118, -75)
    nb:SetText(T("+ New event")); nb:SetScript("OnClick", function() d.OpenEditor("new") end)
    RegFont(nb:GetFontString(), 14, "")
    for _, c in ipairs(cells) do
        c:SetScript("OnDoubleClick", function(self)
            if self.day then selDay = self.day; Refresh(); d:Hide(); d.OpenEditor("new") end
        end)
    end
end
BuildEditor()

---------------------------------------------------------------------
-- Log basis picker
-- When the raid leader's title and raid location disagree, choose per event
-- which raid and difficulty the scores use. (DB.logOv)
---------------------------------------------------------------------
function LG.BuildPicker()
    local P = CreateFrame("Frame", "WarbandCalendarLogBase", UIParent, "BasicFrameTemplateWithInset")
    P:SetSize(560, 420)
    P:SetFrameStrata("FULLSCREEN_DIALOG")
    P:SetPoint("CENTER")
    P:SetMovable(true); P:EnableMouse(true); P:RegisterForDrag("LeftButton")
    P:SetScript("OnDragStart", P.StartMoving); P:SetScript("OnDragStop", P.StopMovingOrSizing)
    P:SetClampedToScreen(true); P:Hide()
    if P.SetTitle then P:SetTitle(T("Log score basis")) elseif P.TitleText then P.TitleText:SetText(T("Log score basis")) end
    local pui = CreateFrame("Frame", nil, P); pui:SetAllPoints()
    local pbg = pui:CreateTexture(nil, "BACKGROUND")
    pbg:SetPoint("TOPLEFT", 6, -26); pbg:SetPoint("BOTTOMRIGHT", -6, 6)
    pbg:SetColorTexture(0.04, 0.04, 0.07, 0.98)
    if P.Inset then P.Inset:Hide() end

    local function PLabel(text, x, y, size, w)
        local fs = FS(pui, size or 13, "LEFT")
        fs:SetPoint("TOPLEFT", x, y); fs:SetText(text)
        if w then fs:SetWidth(w); fs:SetWordWrap(true) end
        return fs
    end
    local who = PLabel("", 18, -34, 15, 520)
    local found = PLabel("", 18, -78, 13, 520); found:SetHeight(34); found:SetJustifyV("TOP")
    PLabel(T("|cffffd100Which raid and difficulty should this event's log scores use?|r"), 18, -118, 13, 520)

    local key, filterIdx, texAll, sel = nil, 1, {}, nil
    local PDIFF = { { name = T("All") }, { name = T("Mythic"), d = 1 }, { name = T("Heroic"), d = 2 }, { name = T("Normal"), d = 3 } }
    local lb = MakeListBox(P, 520, 7, 22)
    lb:SetPoint("TOPLEFT", P, "TOPLEFT", 18, -170)
    local fbtns = {}
    local Redraw2

    local function Btn2(text, x, y, w, onClick)
        local b = CreateFrame("Button", nil, P, "UIPanelButtonTemplate")
        b:SetSize(w, 26); b:SetPoint("TOPLEFT", P, "TOPLEFT", x, y)
        b:SetText(text); b:SetScript("OnClick", onClick)
        RegFont(b:GetFontString(), 13, "")
        return b
    end
    for i, pd in ipairs(PDIFF) do
        fbtns[i] = Btn2(pd.name, 18 + (i - 1) * 76, -142, 70, function() filterIdx = i; Redraw2() end)
    end

    local function IsLfr2(t) return t.isLfr or t.difficultyId == 17 or t.difficultyId == 7 or t.difficultyId == 151 end
    local function Items()
        local want = PDIFF[filterIdx].d
        local items, seen, maxExp = {}, {}, 0
        for _, t in ipairs(texAll) do
            if (t.expansionLevel or 0) > maxExp then maxExp = t.expansionLevel or 0 end
        end
        for i, t in ipairs(texAll) do
            local idx = DIFF_BY_ID[t.difficultyId]
            -- current-expansion raids only, each raid/difficulty once
            local dupKey = LG.RaidBase(t.title) .. "#" .. tostring(idx)
            if not IsLfr2(t) and idx and (not want or idx == want)
               and (t.expansionLevel or 0) >= maxExp and not seen[dupKey] then
                seen[dupKey] = true
                local dd = DIFFICULTY[idx]
                local base = LG.RaidBase(t.title)
                items[#items + 1] = {
                    text = string.format("|cff%02x%02x%02x%s|r  %s", Byte(dd.color[1]), Byte(dd.color[2]), Byte(dd.color[3]), dd.name, base),
                    value = i, base = base, rank = idx, exp = t.expansionLevel or 0,
                }
            end
        end
        table.sort(items, function(a, b)
            if a.exp ~= b.exp then return a.exp > b.exp end
            if a.base ~= b.base then return a.base < b.base end
            return a.rank < b.rank
        end)
        return items
    end

    function Redraw2()
        for i, pd in ipairs(PDIFF) do
            fbtns[i]:SetText((i == filterIdx and "|cffffd100● |r" or "") .. pd.name)
        end
        lb:SetItems(Items(), sel)
    end
    lb.onSelect = function(v) sel = v; Redraw2() end

    Btn2(T("Save this basis"), 18, -374, 160, function()
        if not key then P:Hide(); return end
        local t = sel and texAll[sel]
        if not t then Say(T("Pick a raid and difficulty from the list first.")); return end
        DB.logOv[key] = { label = t.title, diffId = t.difficultyId }
        Say(string.format(T("Log basis set to '%s'."), t.title or "?"))
        P:Hide()
        if f:IsShown() then Refresh() end
        if d:IsShown() then RenderDetail() end
    end)
    Btn2(T("Back to automatic"), 186, -374, 160, function()
        if key then DB.logOv[key] = nil; Say(T("Log basis is automatic again (the event's location).")) end
        P:Hide()
        if f:IsShown() then Refresh() end
        if d:IsShown() then RenderDetail() end
    end)
    Btn2(T("Cancel"), 354, -374, 100, function() P:Hide() end)

    -- opened from the 'Set basis' button in the detail window
    d.logBtn:SetScript("OnClick", function()
        key = d.curKey
        if not key or not DB then return end
        local meta = DB.info[key]
        local ov = DB.logOv[key]
        local title = string.match(key, "^[^|]*|[^|]*|(.*)$") or ""
        title = (string.gsub(title, "|#%d+$", ""))
        who:SetText("|cffffd100" .. title .. "|r")
        local parts = {}
        parts[#parts + 1] = T("Event location: ") .. ((meta and meta.label and meta.label ~= "" and meta.label) or T("|cff999999none|r"))
        local tb = DiffIndexByText(title)
        parts[#parts + 1] = T("Difficulty in title: ") .. (tb and DIFFICULTY[tb].name or T("|cff999999none|r"))
        if ov then parts[#parts + 1] = T("|cffffd100Manual basis now: ") .. (ov.label or "?") .. "|r" end
        found:SetText(table.concat(parts, "\n"))

        texAll = {}
        -- raids only (5-player dungeons are not a log score basis)
        local ok, list = pcall(C_Calendar.EventGetTextures, 0)
        if ok and list then texAll = list end
        -- preselect the current basis
        sel = nil
        local wantLabel = ov and ov.label or (meta and meta.label)
        if wantLabel then
            for i, t in ipairs(texAll) do if t.title == wantLabel then sel = i; break end end
        end
        filterIdx = 1
        Redraw2()
        P:Show()
    end)
end
LG.BuildPicker()

---------------------------------------------------------------------
-- Raid presets
-- Save named rosters of regular raiders (+ an event template)
-- and load them in one go when creating an event or filling an existing one.
-- DB.presets = { { name, members = { { n = "Name-Realm", c = class, r = "T/H/D", bench = true } }, tpl = {...} } }
-- settings: DB.settings.presetTpl (save template), presetBench (split main/bench), presetTent (also save tentative)
---------------------------------------------------------------------
function PR.Opt(k)
    local st = DB and DB.settings or {}
    if k == "tpl" then return st.presetTpl ~= false end
    if k == "bench" then return st.presetBench ~= false end
    if k == "tent" then return st.presetTent ~= false end
end

function PR.List()
    DB.presets = DB.presets or {}
    return DB.presets
end

function PR.Find(name)
    for i, p in ipairs(PR.List()) do if p.name == name then return p, i end end
end

-- my account's character names (without realm) → left out of presets/invites
function PR.Mine()
    local mine = {}
    for _, ch in pairs(DB.chars) do if ch.name then mine[ch.name] = true end end
    return mine
end

function PR.Count(p)
    local main, bench, roles = 0, 0, { T = 0, H = 0, D = 0 }
    for _, m in ipairs(p.members) do
        if m.bench and PR.Opt("bench") then
            bench = bench + 1
        else
            main = main + 1
            if roles[m.r] then roles[m.r] = roles[m.r] + 1 end
        end
    end
    return main, bench, roles
end

function PR.Summary(p)
    local main, bench, roles = PR.Count(p)
    local s = string.format(T("%s %d  (%s %d · %s %d · %s %d)"), PR.Opt("bench") and T("Main") or T("Members"), main,
        RoleText("T"), roles.T, RoleText("H"), roles.H, RoleText("D"), roles.D)
    if PR.Opt("bench") and bench > 0 then s = s .. string.format(T("  ·  bench %d"), bench) end
    return s
end

-- names to invite (name only on the same realm). all = include bench, skip = already invited
function PR.InviteNames(p, all, skip)
    local out, mine = {}, PR.Mine()
    for _, m in ipairs(p.members) do
        local base = string.match(m.n or "", "^(.-)%-") or m.n
        if (all or not m.bench or not PR.Opt("bench")) and not mine[base] then
            local nm = ShortName(m.n)
            if not (skip and (skip[m.n] or skip[nm] or skip[base])) then out[#out + 1] = nm end
        end
    end
    return out
end

-- menu items: 'main' / 'all' per preset (split only when there is a bench)
function PR.MenuItems(onPick)
    local items = {}
    for _, p in ipairs(PR.List()) do
        local main, bench = PR.Count(p)
        local tag = (p.tpl and PR.Opt("tpl")) and T(" |cff66ccff[tpl]|r") or ""
        if PR.Opt("bench") and bench > 0 then
            items[#items + 1] = { text = string.format(T("%s%s  |cff9a9aa8main %d|r"), p.name, tag, main), fn = function() onPick(p, false) end }
            items[#items + 1] = { text = string.format(T("%s%s  |cff9a9aa8all %d|r"), p.name, tag, main + bench), fn = function() onPick(p, true) end }
        else
            items[#items + 1] = { text = string.format(T("%s%s  |cff9a9aa8%d|r"), p.name, tag, main + bench), fn = function() onPick(p, true) end }
        end
    end
    if #items == 0 then
        items[1] = { text = T("|cff9a9aa8No saved presets|r"), fn = function() PR.OpenManager() end }
    end
    return items
end

-- make a preset from the open event's roster (replaces a preset with the same name)
function PR.SaveFromDetail(name)
    name = (string.gsub(name or "", "^%s*(.-)%s*$", "%1"))
    if name == "" then Say(T("Enter a preset name.")); return end
    local list = d.curList or {}
    local mine, SC = PR.Mine(), Scores()
    local members, seen = {}, {}
    for _, q in ipairs(list) do
        local k = Kind(q.status)
        local base = string.match(q.full or q.name or "", "^(.-)%-") or q.name
        if (k == "accept" or (k == "tentative" and PR.Opt("tent"))) and not mine[base] and q.full and not seen[q.full] then
            seen[q.full] = true
            local sc = SC and SC[q.full]
            members[#members + 1] = { n = q.full, c = q.class, r = sc and sc.r or nil }
        end
    end
    if #members == 0 then
        Say(PR.Opt("tent") and T("Nobody accepted or is tentative, so nothing was saved.") or T("Nobody accepted, so nothing was saved."))
        return
    end
    local p = PR.Find(name)
    local old = {}
    if p then
        for _, m in ipairs(p.members) do old[m.n] = m end
    else
        p = { name = name }
        table.insert(PR.List(), p)
    end
    for _, m in ipairs(members) do -- keep roles and bench marks set earlier
        local o = old[m.n]
        if o then m.r = o.r or m.r; m.bench = o.bench end
    end
    p.members, p.updated = members, time()
    if PR.Opt("tpl") then
        local key = d.curKey or ""
        local meta = d.curMeta or {}
        local hh, mm = string.match(key, "^[^|]*|(%d+):(%d+)|")
        local ov = LG.Ov(key)
        p.tpl = {
            title = d.curTitle, desc = meta.desc, etype = meta.etype,
            label = (ov and ov.label) or meta.label, diffId = (ov and ov.diffId) or meta.diffId,
            hour = tonumber(hh), minute = tonumber(mm),
        }
    end
    Say(string.format(T("Saved preset '%s'. %s"), name, PR.Summary(p)))
    if PR.M and PR.M:IsShown() then PR.M.Refresh() end
end

StaticPopupDialogs["WARBANDCAL_PRESET_NAME"] = {
    text = T("Save this event's %s roster as a preset.\nPreset name (an existing preset with the same name is replaced):"),
    button1 = T("Save"), button2 = T("Cancel"), hasEditBox = 1, maxLetters = 40,
    OnAccept = function(self)
        local eb = self.editBox or self.EditBox
        PR.SaveFromDetail(eb and eb:GetText() or "")
    end,
    EditBoxOnEnterPressed = function(self)
        PR.SaveFromDetail(self:GetText() or "")
        self:GetParent():Hide()
    end,
    EditBoxOnEscapePressed = function(self) self:GetParent():Hide() end,
    timeout = 0, whileDead = true, hideOnEscape = true,
}

-- two detail-window buttons: save roster as preset / invite preset
function PR.BuildDetailButtons()
    local function DBtn(label, x, w, fn)
        local b = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
        b:SetSize(w, 28); b:SetText(label)
        b:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", x, 124)
        b:SetScript("OnClick", fn)
        RegFont(b:GetFontString(), 13, "")
        b:Hide()
        return b
    end
    d.presetSave = DBtn(T("Save roster as preset"), 16, 176, function()
        local dlg = StaticPopup_Show("WARBANDCAL_PRESET_NAME", PR.Opt("tent") and T("accepted + tentative") or T("Accepted"))
        if dlg then
            local eb = dlg.editBox or dlg.EditBox
            if eb then eb:SetText(d.curTitle or ""); eb:HighlightText() end
        end
    end)
    d.presetInv = DBtn(T("Invite preset"), 198, 182, function()
        local items = PR.MenuItems(function(p, all)
            -- invite everyone not invited yet
            local skip = {}
            for _, q in ipairs(d.curList or {}) do
                if q.full then skip[q.full] = true end
                if q.name then skip[q.name] = true end
                local base = string.match(q.full or "", "^(.-)%-")
                if base then skip[base] = true end
            end
            local names = PR.InviteNames(p, all, skip)
            if #names == 0 then Say(T("Everyone in the preset is already invited.")); return end
            d.InviteNames(names)
        end)
        items[#items + 1] = { text = T("|cffffd100Manage presets…|r"), fn = function() PR.OpenManager() end }
        ShowMenu(d.presetInv, items, 280)
    end)
end
PR.BuildDetailButtons()  -- build the buttons now

-- Raid night: invite everyone who accepted (accepted / confirmed / signed up) into your group.
-- Your own characters and players already in the group are skipped. A party only holds 5, so
-- after the first invites it waits for someone to join, turns the party into a raid, then goes on.
function PR.GroupTargets()
    local mine, out, seen = PR.Mine(), {}, {}
    for _, q in ipairs(d.curList or {}) do
        local full = q.full or q.name
        local base = string.match(full or "", "^(.-)%-") or full
        if full and Kind(q.status) == "accept" and not mine[base] and not seen[full] then
            seen[full] = true
            local nm = ShortName(full)
            if not (UnitInRaid(nm) or UnitInParty(nm)) then out[#out + 1] = nm end
        end
    end
    return out
end

function PR.UpdateGroupButton()
    if not d.groupInv then return end
    local n = #PR.GroupTargets()
    d.groupInv:SetText(string.format(T("Invite accepted players to group (%d)"), n))
    d.groupInv:SetShown(canEdit and #(d.curList or {}) > 0)  -- creator / moderator of the live event only
    d.groupInv:SetEnabled(n > 0 and not (PR.GI and PR.GI.running))
end

function PR.GroupInvite()
    if not canEdit then Say(T("Only the event's creator or a moderator can do this.")); return end
    if InCombatLockdown() then Say(T("Can't send group invites during combat.")); return end
    if IsInGroup() and not (UnitIsGroupLeader("player") or UnitIsGroupAssistant("player")) then
        Say(T("Only the group leader or an assistant can invite.")); return
    end
    local names = PR.GroupTargets()
    if #names == 0 then Say(T("Everyone who accepted is already in your group.")); return end
    local invite = (C_PartyInfo and C_PartyInfo.InviteUnit) or InviteUnit
    local toRaid = (C_PartyInfo and C_PartyInfo.ConvertToRaid) or ConvertToRaid
    local gi = { running = true, i = 1, sent = 0, wait = 0 }
    PR.GI = gi
    PR.UpdateGroupButton()
    Say(string.format(T("Inviting %d accepted player(s) to the group..."), #names))
    local function done(msg)
        gi.running = false
        if msg then Say(msg) end
        PR.UpdateGroupButton()
    end
    local function step()
        if not gi.running then return end
        if InCombatLockdown() then done(T("Combat started, so group invites stopped. Press the button again afterwards.")); return end
        if gi.i > #names then done(string.format(T("Group invites sent: %d."), gi.sent)); return end
        if not IsInRaid() then
            local members = math.max(GetNumGroupMembers(), 1)
            if gi.sent >= 5 - members then                 -- the party is full of pending invites
                if IsInGroup() and UnitIsGroupLeader("player") and members > 1 then
                    pcall(toRaid)                            -- someone joined: become a raid, then continue
                    gi.sent = 0
                    C_Timer.After(1, step)
                    return
                end
                gi.wait = gi.wait + 1
                if gi.wait > 90 then
                    done(T("Nobody has joined yet, so the party can't become a raid. Press the button again once someone joins."))
                    return
                end
                C_Timer.After(1, step)
                return
            end
        end
        local name = names[gi.i]
        gi.i = gi.i + 1
        if not (UnitInRaid(name) or UnitInParty(name)) then
            pcall(invite, name)
            gi.sent = gi.sent + 1
        end
        C_Timer.After(0.3, step)
    end
    step()
end

d.groupInv = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.groupInv:SetSize(364, 28)
d.groupInv:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 16, 158)
d.groupInv:SetScript("OnClick", function() PR.GroupInvite() end)
RegFont(d.groupInv:GetFontString(), 13, "")
d.groupInv:Hide()

-- preset manager window
function PR.Build()
    local M = CreateFrame("Frame", "WarbandCalendarPresets", UIParent, "BasicFrameTemplateWithInset")
    PR.M = M
    M:SetSize(660, 540); M:SetPoint("CENTER"); M:SetFrameStrata("DIALOG")
    M:SetMovable(true); M:EnableMouse(true); M:RegisterForDrag("LeftButton"); M:SetClampedToScreen(true)
    M:SetScript("OnDragStart", M.StartMoving); M:SetScript("OnDragStop", M.StopMovingOrSizing)
    M:Hide()
    if M.SetTitle then M:SetTitle(T("Raid presets")) elseif M.TitleText then M.TitleText:SetText(T("Raid presets")) end
    tinsert(UISpecialFrames, "WarbandCalendarPresets")
    if M.Inset then M.Inset:Hide() end
    local mbgf = CreateFrame("Frame", nil, M)
    mbgf:SetPoint("TOPLEFT", 6, -26); mbgf:SetPoint("BOTTOMRIGHT", -6, 6)
    local mbg = mbgf:CreateTexture(nil, "BACKGROUND"); mbg:SetAllPoints()
    mbg:SetColorTexture(0.04, 0.04, 0.07, 0.98)
    local mui = CreateFrame("Frame", nil, M); mui:SetAllPoints()

    local function L(text, x, y, size, w)
        local fs = FS(mui, size or 13, "LEFT"); fs:SetPoint("TOPLEFT", x, y); fs:SetText(text)
        if w then fs:SetWidth(w); fs:SetWordWrap(false) end
        return fs
    end
    local function B(text, x, y, w, fn)
        local b = CreateFrame("Button", nil, M, "UIPanelButtonTemplate")
        b:SetSize(w, 26); b:SetPoint("TOPLEFT", M, "TOPLEFT", x, y)
        b:SetText(text); b:SetScript("OnClick", fn)
        RegFont(b:GetFontString(), 13, "")
        return b
    end
    local function E(x, y, w)
        local eb = CreateFrame("EditBox", nil, M, "InputBoxTemplate")
        eb:SetAutoFocus(false); eb:SetSize(w, 24); eb:SetPoint("TOPLEFT", M, "TOPLEFT", x + 6, y)
        eb:SetMaxLetters(200)
        RegFont(eb, 13, "")
        eb:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
        return eb
    end

    local cur -- currently selected preset
    L(T("|cffffd100Presets|r"), 18, -36, 15)
    local plist = MakeListBox(M, 210, 15, 22)
    plist:SetPoint("TOPLEFT", M, "TOPLEFT", 18, -60)
    B(T("New preset"), 18, -404, 102, function()
        local n, i = T("New preset"), 1
        while PR.Find(n) do i = i + 1; n = T("New preset ") .. i end
        local p = { name = n, members = {}, updated = time() }
        table.insert(PR.List(), p); cur = p; M.Refresh()
    end)
    B(T("|cffff6060Delete|r"), 126, -404, 102, function()
        if not cur then return end
        for i, p in ipairs(PR.List()) do if p == cur then table.remove(PR.List(), i); break end end
        Say(T("Deleted preset '") .. cur.name .. T("'.")); cur = nil; M.Refresh()
    end)
    local hint = L(T("|cff9a9aa8You can also use 'Save roster as preset'|r\n|cff9a9aa8in an event's details.|r"), 18, -440, 11)
    hint:SetWidth(220); hint:SetWordWrap(true)

    local RX2 = 250
    L(T("Name"), RX2, -40, 13)
    local nameEB = E(RX2 + 34, -36, 220)
    nameEB:SetScript("OnEnterPressed", function(self)
        local n = (string.gsub(self:GetText() or "", "^%s*(.-)%s*$", "%1"))
        self:ClearFocus()
        if not cur or n == "" or n == cur.name then return end
        if PR.Find(n) then Say(T("A preset with that name already exists.")); self:SetText(cur.name); return end
        cur.name = n; M.Refresh()
    end)
    L(T("|cff9a9aa8Press Enter to rename|r"), RX2 + 268, -41, 11)
    local sum = L("", RX2, -72, 13, 390)
    local tplFS = L("", RX2, -96, 12, 296)
    local tplClear = B(T("Clear template"), RX2 + 300, -91, 90, function()
        if cur then cur.tpl = nil; M.Refresh() end
    end)

    L(T("|cffffd100Members|r  |cff9a9aa8(click: role · main/bench · remove)|r"), RX2, -124, 13)
    local mlist = MakeListBox(M, 390, 12, 22)
    mlist:SetPoint("TOPLEFT", M, "TOPLEFT", RX2, -146)

    L(T("Add names (comma-separated, Name-Realm for other realms)"), RX2, -428, 12)
    local addEB = E(RX2, -448, 300)
    local function AddNames()
        if not cur then Say(T("Pick a preset on the left or create a new one first.")); return end
        local have, n = {}, 0
        for _, m in ipairs(cur.members) do have[m.n] = true end
        for nm in string.gmatch(addEB:GetText() or "", "[^,;%s]+") do
            local full = FullName(nm)
            if not have[full] then have[full] = true; cur.members[#cur.members + 1] = { n = full }; n = n + 1 end
        end
        addEB:SetText(""); addEB:ClearFocus()
        if n > 0 then Say(n .. T(" added.")) end
        M.Refresh()
    end
    addEB:SetScript("OnEnterPressed", AddNames)
    B(T("Add"), RX2 + 312, -447, 78, AddNames)
    B(T("Close"), 548, -496, 92, function() M:Hide() end)

    local ROLE_ORDER = { T = 1, H = 2, D = 3 }
    local function Sorted(p)
        local arr = {}
        for i, m in ipairs(p.members) do arr[#arr + 1] = { m = m, i = i } end
        table.sort(arr, function(a, b)
            local ab = (a.m.bench and PR.Opt("bench")) and 1 or 0
            local bb = (b.m.bench and PR.Opt("bench")) and 1 or 0
            if ab ~= bb then return ab < bb end
            local ar, br = ROLE_ORDER[a.m.r] or 4, ROLE_ORDER[b.m.r] or 4
            if ar ~= br then return ar < br end
            return (a.m.n or "") < (b.m.n or "")
        end)
        return arr
    end

    local function MemberMenu(m)
        local items = {}
        for _, code in ipairs({ "T", "H", "D" }) do
            items[#items + 1] = { text = ((m.r == code) and "|cffffd100● |r" or "") .. RoleText(code) .. T(" role"),
                                  fn = function() m.r = code; M.Refresh() end }
        end
        items[#items + 1] = { text = T("No role"), fn = function() m.r = nil; M.Refresh() end }
        if PR.Opt("bench") then
            items[#items + 1] = { text = m.bench and T("Move to main") or T("Move to bench"),
                                  fn = function() m.bench = (not m.bench) or nil; M.Refresh() end }
        end
        items[#items + 1] = { text = T("|cffff6060Remove from roster|r"), fn = function()
            for i, x in ipairs(cur.members) do if x == m then table.remove(cur.members, i); break end end
            M.Refresh()
        end }
        ShowMenu(mlist, items, 180)
    end

    plist.onSelect = function(i) cur = PR.List()[i]; M.Refresh() end
    mlist.onSelect = function(i) if cur and cur.members[i] then MemberMenu(cur.members[i]) end end

    function M.Refresh()
        local items, sel = {}, nil
        for i, p in ipairs(PR.List()) do
            items[#items + 1] = { text = p.name .. "  |cff9a9aa8" .. #p.members .. T("|r"), value = i }
            if p == cur then sel = i end
        end
        if not sel and #items > 0 then cur = PR.List()[1]; sel = 1 end
        plist:SetItems(items, sel)
        if not cur then
            nameEB:SetText(""); sum:SetText(T("|cff9a9aa8Create one with 'New preset' at the bottom left.|r"))
            tplFS:SetText(""); tplClear:Hide(); mlist:SetItems({}, nil)
            return
        end
        if not nameEB:HasFocus() then nameEB:SetText(cur.name) end
        sum:SetText(PR.Summary(cur))
        local t = cur.tpl
        if PR.Opt("tpl") and t then
            local idx = (t.diffId and DIFF_BY_ID[t.diffId]) or DiffIndexByText(t.label)
            tplFS:SetText(string.format(T("Template: %s%s%s"),
                (t.title and t.title ~= "") and ("'" .. t.title .. "'  ") or "",
                t.label and (LG.RaidBase(t.label) .. (idx and (" " .. DIFFICULTY[idx].name) or "") .. "  ") or "",
                t.hour and string.format("%02d:%02d", t.hour, t.minute or 0) or ""))
            tplClear:Show()
        else
            tplFS:SetText(PR.Opt("tpl") and T("|cff9a9aa8No template (saving from an event's details includes one)|r") or "")
            tplClear:Hide()
        end
        local mi = {}
        for _, e in ipairs(Sorted(cur)) do
            local m = e.m
            local role = m.r and ("|cff" .. ROLE_HEX[m.r] .. "[" .. ROLE_NAMES[m.r] .. "]|r ") or "|cff666670[ - ]|r "
            local bench = (m.bench and PR.Opt("bench")) and T("  |cff9a9aa8(bench)|r") or ""
            mi[#mi + 1] = { text = role .. ColoredName(ShortName(m.n), m.c) .. bench, value = e.i }
        end
        mlist:SetItems(mi, nil)
    end
    M:SetScript("OnShow", function()
        local c = DB and DB.settings.bg
        if c then mbg:SetColorTexture(c[1], c[2], c[3], c[4] or 0.97) end
        M.Refresh()
    end)
end
PR.Build()

function PR.OpenManager() PR.M:Show() end


---------------------------------------------------------------------
-- Alerts / reminders
-- · unanswered events: login summary, new invites, 24h/3h before start
-- · events I accepted / am tentative for: 60/10 minutes before start (change with /wcal alert lead 60 10)
-- · unanswered count on the minimap button
---------------------------------------------------------------------
local DEFAULT_LEAD = { 10, 60 }   -- minutes (ascending)
local NAG_MIN = { 180, 1440 }     -- unanswered events: 3h and 24h before start
local WINDOW_DAYS = 14

local function Lead()
    local l = DB.settings.lead
    return (l and #l > 0) and l or DEFAULT_LEAD
end

local function Nag()
    local l = DB.settings.nag
    return (l and #l > 0) and l or NAG_MIN
end

-- calendar times are server time, so correct for the local clock offset (rounded to 15 minutes)
local function RealmOffset() return f.RealmOffset() end

-- merge every saved character's upcoming events by (time + title)
local function UpcomingEvents(days)
    local now = time() + RealmOffset()                   -- realm clock (event dates are realm dates)
    local from = date("%Y-%m-%d", now - 86400)
    local to = date("%Y-%m-%d", now + days * 86400)
    local byBase, list = {}, {}
    for ck, char in pairs(DB.chars) do
        for dk, evs in pairs(char.events) do
            if dk >= from and dk <= to then
                for _, e in ipairs(evs) do
                    local m2 = Group(list, byBase, dk, e, function(base, id)
                        local y, mo, dd = string.match(dk, "^(%d+)-(%d+)-(%d+)")
                        return { key = id and (base .. "|#" .. id) or base, base = base, id = id, title = e.title,
                                 hour = e.hour, minute = e.minute, dateKey = dk, month = tonumber(mo), day = tonumber(dd), chars = {},
                                 ts = time({ year = tonumber(y), month = tonumber(mo), day = tonumber(dd), hour = e.hour, min = e.minute, sec = 0 }) }
                    end)
                    m2.chars[#m2.chars + 1] = { name = char.name or ck, class = char.class, status = e.status }
                    if e.locked then m2.locked = true end
                end
            end
        end
    end
    table.sort(list, function(a, b) if a.ts ~= b.ts then return a.ts < b.ts end return (a.id or 0) < (b.id or 0) end)
    for _, ev in ipairs(list) do table.sort(ev.chars, function(a, b) return a.name < b.name end) end
    Annotate(list, function(ev) return ev.dateKey .. ev.hour * 60 + ev.minute end)
    return list
end
-- the right panel's 'Upcoming' tab uses the same list
f.Upcoming = UpcomingEvents

local function EvLabel(ev)
    local idx = LG.Diff(ev.key, DB.info[ev.key], ev.title)
    local dn = idx and (" (" .. DIFFICULTY[idx].name .. ")") or ""
    return string.format("%d/%d %02d:%02d %s%s", ev.month, ev.day, ev.hour, ev.minute, DispTitle(ev), dn)
end

local function Human(sec)
    local m = math.floor(sec / 60 + 0.5)
    if m >= 60 then return string.format(T("%dh %dm"), math.floor(m / 60), m % 60) end
    return string.format(T("%dm"), math.max(m, 0))
end

local function WhoLine(ev, want)
    local parts = {}
    for _, c in ipairs(ev.chars) do
        if Kind(c.status) == want then parts[#parts + 1] = ColoredName(c.name, c.class) end
    end
    return table.concat(parts, ", ")
end

-- on-screen alert (left-click: open that day, right-click: close)
local alertQueue, alertToken = {}, 0
local ALERT_GRAY = { 0.62, 0.62, 0.68 }
-- response status pill: { text, r, g, b }
local PILL = {
    pending = { T("Needs reply"), 1.00, 0.30, 0.30 },
    accept = { T("Attending"), 0.30, 1.00, 0.30 },
    tentative = { T("Tentative"), 1.00, 0.65, 0.15 },
}

local function Mix(a, b, t) return a + (b - a) * t end

-- alert styles (pick one with a live preview in settings)
local ALERT_STYLES = {
    modern  = { name = T("Modern"),   w = 560, h = 82, edge = 0, topLine = 3, bar = 0, icon = 36, iconPad = 4,
                titleSize = 16, textSize = 13, flags = "", timer = 2, bgMix = 0.10, glow = 0,    halo = 0 },
    classic = { name = T("Classic"), w = 580, h = 86, edge = 2, topLine = 0, bar = 7, icon = 46, iconPad = 3,
                titleSize = 17, textSize = 14, flags = "OUTLINE", timer = 3, bgMix = 0.14, glow = 0.14, halo = 0 },
    minimal = { name = T("Minimal"), w = 440, h = 52, edge = 0, topLine = 0, bar = 5, icon = 0,  iconPad = 0,
                titleSize = 14, textSize = 12, flags = "OUTLINE", timer = 2, bgMix = 0.10, glow = 0,    halo = 0, oneLine = true },
    neon    = { name = T("Neon"),   w = 580, h = 86, edge = 2, topLine = 0, bar = 0, icon = 46, iconPad = 3,
                titleSize = 17, textSize = 14, flags = "OUTLINE", timer = 3, bgMix = 0.22, glow = 0.28, halo = 0.30 },
}
local ALERT_ORDER = { "modern", "classic", "minimal", "neon" }

-- factory for one alert frame (real alerts and the settings preview share this code)
local function MakeAlert(parent, name, clickable)
    local fr = CreateFrame(clickable and "Button" or "Frame", name, parent)
    fr:SetSize(560, 82)
    if clickable then fr:RegisterForClicks("LeftButtonUp", "RightButtonUp") end

    fr.halo = fr:CreateTexture(nil, "BACKGROUND", nil, -3)       -- soft outer glow
    fr.halo:SetPoint("TOPLEFT", -5, 5); fr.halo:SetPoint("BOTTOMRIGHT", 5, -5)
    fr.edge = {}                                                 -- 4 border edges
    for i = 1, 4 do fr.edge[i] = fr:CreateTexture(nil, "BACKGROUND", nil, -2) end
    fr.edge[1]:SetPoint("TOPLEFT", -1, 1);     fr.edge[1]:SetPoint("TOPRIGHT", 1, 1)
    fr.edge[2]:SetPoint("BOTTOMLEFT", -1, -1); fr.edge[2]:SetPoint("BOTTOMRIGHT", 1, -1)
    fr.edge[3]:SetPoint("TOPLEFT", -1, 1);     fr.edge[3]:SetPoint("BOTTOMLEFT", -1, -1)
    fr.edge[4]:SetPoint("TOPRIGHT", 1, 1);     fr.edge[4]:SetPoint("BOTTOMRIGHT", 1, -1)
    fr.bg = fr:CreateTexture(nil, "BACKGROUND")
    fr.bg:SetAllPoints(); fr.bg:SetColorTexture(0.07, 0.07, 0.10, 0.97)
    fr.glow = fr:CreateTexture(nil, "BORDER")                    -- soft glow at the top
    fr.glow:SetPoint("TOPLEFT"); fr.glow:SetPoint("TOPRIGHT"); fr.glow:SetHeight(28)
    fr.topLine = fr:CreateTexture(nil, "ARTWORK")                -- accent line at the top
    fr.topLine:SetPoint("TOPLEFT"); fr.topLine:SetPoint("TOPRIGHT")
    fr.bar = fr:CreateTexture(nil, "ARTWORK")                    -- left stripe
    fr.bar:SetPoint("TOPLEFT"); fr.bar:SetPoint("BOTTOMLEFT")
    fr.iconEdge = fr:CreateTexture(nil, "ARTWORK")
    fr.cal = MakeCalIcon(fr, 36)
    fr.pillBg = fr:CreateTexture(nil, "ARTWORK")
    fr.pill = FS(fr, 12, "CENTER")
    fr.title = FS(fr, 16, "LEFT"); fr.title:SetWordWrap(false)
    fr.text = FS(fr, 13, "LEFT")
    fr.text:SetJustifyV("TOP")
    fr.timer = fr:CreateTexture(nil, "OVERLAY")                  -- time-left bar
    fr.timer:SetPoint("BOTTOMLEFT", 0, 0)

    -- apply the style (size / layout / text)
    function fr:Layout(key)
        local st = ALERT_STYLES[key] or ALERT_STYLES.modern
        self.st = st
        self:SetSize(st.w, st.h)
        for i = 1, 4 do self.edge[i]:SetShown(st.edge > 0) end
        if st.edge > 0 then
            self.edge[1]:SetHeight(st.edge); self.edge[2]:SetHeight(st.edge)
            self.edge[3]:SetWidth(st.edge);  self.edge[4]:SetWidth(st.edge)
        end
        self.halo:SetShown(st.halo > 0)
        self.glow:SetShown(st.glow > 0)
        self.topLine:SetShown(st.topLine > 0)
        if st.topLine > 0 then self.topLine:SetHeight(st.topLine) end
        self.bar:SetShown(st.bar > 0)
        if st.bar > 0 then self.bar:SetWidth(st.bar) end

        local x = st.bar + 16
        local hasIcon = st.icon > 0
        self.iconEdge:SetShown(hasIcon); self.cal:SetShown(hasIcon)
        if hasIcon then
            local es = st.icon + st.iconPad * 2
            self.iconEdge:ClearAllPoints(); self.iconEdge:SetPoint("LEFT", self, "LEFT", x, 0); self.iconEdge:SetSize(es, es)
            self.cal:ClearAllPoints(); self.cal:SetPoint("CENTER", self.iconEdge, "CENTER"); self.cal:SetSize(st.icon, st.icon)
            x = x + es + 14
        end

        local pillW, top = 76, st.oneLine and 9 or 13
        SetFS(self.title, st.titleSize, st.flags)
        SetFS(self.text, st.textSize, st.flags)
        SetFS(self.pill, 12, st.flags)
        self.pillBg:ClearAllPoints(); self.pillBg:SetPoint("TOPRIGHT", -12, -(top - 2)); self.pillBg:SetSize(pillW, 20)
        self.pill:ClearAllPoints(); self.pill:SetPoint("CENTER", self.pillBg, "CENTER")
        self.title:ClearAllPoints(); self.title:SetPoint("TOPLEFT", x, -top)
        self.title:SetWidth(st.w - x - pillW - 26)
        self.text:ClearAllPoints()
        if st.oneLine then
            self.text:SetPoint("TOPLEFT", x, -(top + st.titleSize + 4))
            self.text:SetSize(st.w - x - 14, 16); self.text:SetWordWrap(false)
        else
            local ty = top + st.titleSize + 8
            self.text:SetPoint("TOPLEFT", x, -ty)
            self.text:SetSize(st.w - x - 14, st.h - ty - 8); self.text:SetWordWrap(true)
        end
        self.timer:SetHeight(st.timer)
        self.timer:SetWidth(st.w)
    end

    -- fill color and content (a = { kind, color, title, text })
    function fr:Fill(a)
        local st = self.st or ALERT_STYLES.modern
        local c = a.color
        local base = (DB and DB.settings.bg) or { 0.07, 0.07, 0.10 }
        for _, e in ipairs(self.edge) do e:SetColorTexture(c[1], c[2], c[3], 0.95) end
        self.halo:SetColorTexture(c[1], c[2], c[3], st.halo)
        self.bg:SetColorTexture(Mix(base[1], c[1], st.bgMix), Mix(base[2], c[2], st.bgMix), Mix(base[3], c[3], st.bgMix), 0.97)
        self.glow:SetColorTexture(c[1], c[2], c[3], st.glow)
        self.topLine:SetColorTexture(c[1], c[2], c[3], 1)
        self.bar:SetColorTexture(c[1], c[2], c[3], 1)
        self.iconEdge:SetColorTexture(c[1], c[2], c[3], st.iconPad > 3 and 0.30 or 1)
        self.cal:SetHead(c[1], c[2], c[3])
        local today = C_DateAndTime.GetCurrentCalendarTime()
        self.cal:SetDay(a.day or (today and today.monthDay))
        self.timer:SetColorTexture(c[1], c[2], c[3], 0.9)
        local pl = PILL[a.kind] or PILL.pending
        self.pillBg:SetColorTexture(pl[2], pl[3], pl[4], 0.22)
        self.pill:SetText(pl[1])
        self.pill:SetTextColor(pl[2], pl[3], pl[4])
        self.title:SetText(a.title)
        self.text:SetText(a.text)
        if st.oneLine then self.text:SetText((string.gsub(a.text or "", "\n.*", ""))) end
    end

    fr:Layout("modern")
    return fr
end

local alert = MakeAlert(UIParent, "WarbandCalendarAlert", true)
alert:SetPoint("TOP", UIParent, "TOP", 0, -150)
alert:SetFrameStrata("FULLSCREEN_DIALOG")
alert:Hide()

local function FocusEvent(ev)
    local y, m, dd = string.match(ev.dateKey, "^(%d+)-(%d+)-(%d+)")
    viewYear, viewMonth, selDay = tonumber(y), tonumber(m), tonumber(dd)
    f:Show()
    Refresh()
end

local function ShowNextAlert()
    local a = table.remove(alertQueue, 1)
    if not a then alert:Hide(); alert:SetScript("OnUpdate", nil); return end
    alertToken = alertToken + 1
    local token = alertToken
    local secs = DB.settings.alertSecs or 12
    alert.ev = a.ev
    alert:Layout(DB.settings.alertStyle)
    alert:Fill(a)
    alert.t0, alert.dur = GetTime(), secs
    alert:SetAlpha(0)
    alert:Show()
    -- fades in (0.25s) and out (0.4s); the bottom bar shows the time left
    alert:SetScript("OnUpdate", function(self)
        local t = GetTime() - self.t0
        local alpha = math.min(1, t / 0.25)
        if t > self.dur - 0.4 then alpha = math.max(0, (self.dur - t) / 0.4) end
        self:SetAlpha(alpha)
        self.timer:SetWidth(math.max(1, self.st.w * (1 - t / self.dur)))
    end)
    C_Timer.After(secs, function() if alertToken == token then ShowNextAlert() end end)
end

alert:SetScript("OnClick", function(self, btn)
    if btn == "LeftButton" and self.ev then FocusEvent(self.ev) end
    alertToken = alertToken + 1
    ShowNextAlert()
end)

local SOUNDS = {
    { key = "READY_CHECK", name = T("Ready check"), id = 8960 },
    { key = "RAID_WARNING", name = T("Raid warning"), id = 8959 },
    { key = "ALARM_CLOCK_WARNING_3", name = T("Alarm"), id = 12867 },
    { key = "TELL_MESSAGE", name = T("Whisper"), id = 3081 },
    { key = "OFF", name = T("Off") },
}
local function SoundKey()
    local k = DB.settings.soundKey
    if k then return k end
    return (DB.settings.sound == false) and "OFF" or "READY_CHECK"
end
local function PlayKey(key)
    if key == "OFF" or not PlaySound then return end
    for _, so in ipairs(SOUNDS) do
        if so.key == key then
            PlaySound((SOUNDKIT and SOUNDKIT[key]) or so.id, "Master")
            return
        end
    end
end
local function Ping() PlayKey(SoundKey()) end

-- alert color: mythic = orange, heroic = purple, normal = blue. gray when tentative or the difficulty is unknown
local function AlertColor(kind, ev, diffOverride)
    local idx = diffOverride
    if idx == nil and ev and DB then idx = LG.Diff(ev.key, DB.info[ev.key], ev.title) end
    local d = idx and idx > 0 and DIFFICULTY[idx] or nil
    if kind == "tentative" or not d then return ALERT_GRAY, d and d.name end
    return d.color, d.name
end

local function AlertTitle(color, dname, title)
    if not dname then return title end
    return string.format("|cff%02x%02x%02x%s|r  %s", Byte(color[1]), Byte(color[2]), Byte(color[3]), dname, title)
end

local function Notify(kind, title, text, ev, diffOverride)
    local color, dname = AlertColor(kind, ev, diffOverride)
    local shown = AlertTitle(color, dname, title)
    Say(shown .. " - " .. text)
    alertQueue[#alertQueue + 1] = { kind = kind, color = color, title = shown, text = text, ev = ev, day = ev and ev.day }
    if not alert:IsShown() then ShowNextAlert() end
    Ping()
end

-- unanswered count on the minimap button
mm.count = FS(mm, 13, "CENTER")
mm.count:SetPoint("TOPRIGHT", mm, "TOPRIGHT", 5, 3)
mm.count:SetTextColor(1, 0.25, 0.25)
local function UpdateBadge(n)
    mm.count:SetText((n and n > 0 and not DB.settings.alertsOff) and tostring(n) or "")
end

-- alerts on/off button in the header
local alertBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
alertBtn:SetSize(84, 28)
alertBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X + 72, -38)
local function UpdateAlertButton()
    alertBtn:SetText(DB and DB.settings.alertsOff and T("Alerts: Off") or T("Alerts: On"))
end

-- fire each alert once: return the smallest ascending threshold (minutes) that applies now
local function Due(ev, prefix, list, untilSec)
    local hit
    for _, m in ipairs(list) do
        if untilSec <= m * 60 then hit = m; break end
    end
    if not hit then return nil end
    local fired = DB.settings.fired
    if fired[ev.key .. "#" .. prefix .. hit] then return nil end
    for _, m in ipairs(list) do
        if m >= hit then fired[ev.key .. "#" .. prefix .. m] = time() end
    end
    return hit
end

local summaryDone = false

function CheckReminders()
    if not DB then return end
    local events = UpcomingEvents(WINDOW_DAYS)
    local now, off = GetServerTime(), RealmOffset()
    local quiet = not summaryDone          -- the first check after login shows one summary instead of single alerts
    local pending, today, attend = {}, {}, {}
    local first = not DB.settings.seenInit

    for _, ev in ipairs(events) do
        local untilSec = (ev.ts - off) - now
        local kind = MyKind(ev)
        if kind == "pending" and untilSec > -3600 then pending[#pending + 1] = ev end
        if (kind == "accept" or kind == "tentative") and untilSec > 0 and untilSec < 86400 then today[#today + 1] = ev end
        if (kind == "accept" or kind == "tentative") and untilSec > -300 then attend[#attend + 1] = ev end

        if not DB.settings.alertsOff and untilSec > -300 then
            if kind == "pending" then
                if not DB.seen[ev.key] then
                    DB.seen[ev.key] = now
                    if not first and not quiet then
                        Notify("pending", T("New invite"), EvLabel(ev) .. T(" · not answered yet\nInvited: ") .. WhoLine(ev, "pending"), ev)
                    end
                end
                local hit = Due(ev, "U", Nag(), untilSec)
                if hit and not quiet then
                    Notify("pending", T("Unanswered event"), EvLabel(ev) .. " · " .. Human(untilSec) .. T(" until start\nInvited: ") .. WhoLine(ev, "pending"), ev)
                end
                -- repeat alert every N minutes (0 = off)
                local rep = DB.settings.repeatMin or 0
                if rep > 0 and not quiet then
                    local rk = ev.key .. "#R"
                    local last = DB.settings.fired[rk]
                    if not last then
                        DB.settings.fired[rk] = time()
                    elseif time() - last >= rep * 60 and not hit then
                        DB.settings.fired[rk] = time()
                        Notify("pending", T("Unanswered event"), EvLabel(ev) .. " · " .. Human(untilSec) .. T(" until start\nInvited: ") .. WhoLine(ev, "pending"), ev)
                    end
                end
            elseif kind == "accept" or kind == "tentative" then
                local hit = Due(ev, "L", Lead(), untilSec)
                if hit then
                    local who = WhoLine(ev, kind)
                    Notify(kind, T("Starting soon (in ") .. Human(untilSec) .. T(")"),
                        EvLabel(ev) .. (who ~= "" and (T("\nAttending: ") .. who) or ""), ev)
                end
            end
        end
    end
    -- warn once when events I accepted / am tentative for overlap
    for i = 1, #attend do
        for j = i + 1, #attend do
            local a, b = attend[i], attend[j]
            local tag = a.key .. "#O#" .. b.key
            if a.ts == b.ts and not DB.settings.alertsOff and not DB.settings.fired[tag] then
                DB.settings.fired[tag] = time()
                Notify("tentative", T("Your events overlap"), EvLabel(a) .. "\n" .. EvLabel(b), a)
            end
        end
    end
    DB.settings.seenInit = true

    -- summary right after login
    if quiet and not DB.settings.alertsOff then
        summaryDone = true
        if #pending > 0 then
            local lines = {}
            for i = 1, math.min(#pending, 3) do lines[#lines + 1] = EvLabel(pending[i]) end
            Notify("pending", T("Unanswered: ") .. #pending .. T(" event(s)"),
                table.concat(lines, "\n") .. (#pending > 3 and (T("\n…and ") .. (#pending - 3) .. T(" event(s)")) or ""), pending[1], 0)
        end
        for _, ev in ipairs(today) do
            Say(T("Attending in the next 24 hours: ") .. EvLabel(ev) .. " (" .. WhoLine(ev, MyKind(ev)) .. ")")
        end
    end

    UpdateBadge(#pending)

    -- clean up old alert records
    local cutoff = time() - 3 * 86400
    for k, t in pairs(DB.settings.fired) do if t < cutoff then DB.settings.fired[k] = nil end end
    for k, t in pairs(DB.seen) do if t < cutoff then DB.seen[k] = nil end end
end

alertBtn:SetScript("OnClick", function()
    if not DB then return end
    DB.settings.alertsOff = not DB.settings.alertsOff
    UpdateAlertButton()
    CheckReminders()
end)

---------------------------------------------------------------------
-- Settings window: alert timing/sound, UI scale, font, background color
---------------------------------------------------------------------
-- The settings window is built in its own function (each function has its own 200-local limit)
-- and only exports what the events/slash commands use
local S, ApplyAll, ApplyScale
local function BuildSettings()
local BG_DARKEN = 0.26 -- swatch colors are darkened this much for the window background (keeps text readable)
local BG_PRESETS = {
    { T("Navy"), 0.20, 0.27, 0.78 }, { T("Black"), 0.00, 0.00, 0.00 }, { T("Gray"), 0.55, 0.55, 0.58 }, { T("Brown"), 0.55, 0.34, 0.17 },
    { T("Green"), 0.20, 0.60, 0.30 }, { T("Purple"), 0.50, 0.28, 0.72 }, { T("Red"), 0.70, 0.20, 0.22 }, { T("Teal"), 0.15, 0.55, 0.60 },
}
local DEFAULT_BG = { BG_PRESETS[1][2] * BG_DARKEN, BG_PRESETS[1][3] * BG_DARKEN, BG_PRESETS[1][4] * BG_DARKEN, 0.97 }
local function Cl(x) return math.max(0, math.min(1, x)) end
local function BgColor() return (DB and DB.settings.bg) or DEFAULT_BG end
local function BgMut()
    local b = DB.settings.bg
    if not b then
        b = { DEFAULT_BG[1], DEFAULT_BG[2], DEFAULT_BG[3], DEFAULT_BG[4] }
        DB.settings.bg = b
    end
    return b
end

-- font choices: the game's own fonts (paths match the client language automatically)
local FONT_CHOICES = {}
local function AddFont(name, path)
    if not path or path == "" then return end
    for _, c in ipairs(FONT_CHOICES) do if c.path == path then return end end
    FONT_CHOICES[#FONT_CHOICES + 1] = { name = name, path = path }
end
AddFont(T("Game default"), STANDARD_TEXT_FONT)
AddFont(T("Bold"), UNIT_NAME_FONT)
AddFont(T("Damage numbers"), DAMAGE_TEXT_FONT)
AddFont(T("Nameplates"), NAMEPLATE_FONT)

S = CreateFrame("Frame", "WarbandCalendarSettings", UIParent, "BasicFrameTemplateWithInset")
S:SetSize(840, 1022)
S:SetPoint("CENTER", 0, 30)
S:SetFrameStrata("DIALOG")
S:SetMovable(true); S:EnableMouse(true); S:SetClampedToScreen(true)
S:RegisterForDrag("LeftButton")
S:SetScript("OnDragStart", S.StartMoving)
S:SetScript("OnDragStop", S.StopMovingOrSizing)
S:Hide()
if S.SetTitle then S:SetTitle(T("Warband Calendar settings")) elseif S.TitleText then S.TitleText:SetText(T("Warband Calendar settings")) end
tinsert(UISpecialFrames, "WarbandCalendarSettings")

local sBgFrame = CreateFrame("Frame", nil, S)
sBgFrame:SetPoint("TOPLEFT", S, "TOPLEFT", 6, -26)
sBgFrame:SetPoint("BOTTOMRIGHT", S, "BOTTOMRIGHT", -6, 6)
local sBg = sBgFrame:CreateTexture(nil, "BACKGROUND")
sBg:SetAllPoints()
sBg:SetColorTexture(DEFAULT_BG[1], DEFAULT_BG[2], DEFAULT_BG[3], DEFAULT_BG[4])
-- text in a separate frame so it draws above the background
local sui = CreateFrame("Frame", nil, S)
sui:SetAllPoints()
if S.Inset then S.Inset:Hide() end
S.sliders, S.edits = {}, {}

local fontTester = S:CreateFontString(nil, "OVERLAY") -- used to check that a font path works

-- apply theme / font / scale
local function ApplyTheme()
    local c = BgColor()
    local r, g, b, a = c[1], c[2], c[3], c[4] or 0.97
    bgDark:SetColorTexture(r, g, b, a)
    dBg:SetColorTexture(r, g, b, a)
    sBg:SetColorTexture(r, g, b, a)
    menu.bg:SetColorTexture(Cl(r + 0.02), Cl(g + 0.02), Cl(b + 0.03), 0.98)
    alert.bg:SetColorTexture(r, g, b, 0.97)
    for _, cell in ipairs(cells) do
        -- cells keep the background's hue (brighter) instead of graying it out
        cell.bg:SetColorTexture(Cl(r * 1.4 + 0.05), Cl(g * 1.4 + 0.05), Cl(b * 1.4 + 0.07), 1)
        cell.edge:SetColorTexture(Cl(r * 2.2 + 0.18), Cl(g * 2.2 + 0.18), Cl(b * 2.2 + 0.24), 1)
    end
end

local function ApplyFonts()
    for _, r in ipairs(FONT_REG) do pcall(r.fs.SetFont, r.fs, FONT, r.size + FSIZE, r.flags) end
end

-- check that a font path is usable (SetFont errors on bad values, hence pcall)
local function FontWorks(path)
    local ok, res = pcall(fontTester.SetFont, fontTester, path, 12, "")
    return ok and res ~= false
end

-- parse input: a game font name such as 'GameFontWhite' becomes that font's file path
local function ResolveFontPath(text)
    text = string.gsub(text or "", "^%s*(.-)%s*$", "%1")
    if text == "" then return nil end
    local obj = _G[text]
    if type(obj) == "table" and obj.GetFont then
        local ok, file = pcall(obj.GetFont, obj)
        if ok and file then return file end
    end
    return text
end

function ApplyScale() f:SetScale(DB.settings.scale or 1) end

local function SetFontPath(input)
    local path = ResolveFontPath(input)
    if path and not FontWorks(path) then
        Say(T("Can't load the font: ") .. tostring(input) .. T("  (font file path e.g. Fonts\\2002B.TTF, or a game font name e.g. GameFontNormal)"))
        return false
    end
    DB.settings.font = path
    FONT = path or STANDARD_TEXT_FONT
    ApplyFonts()
    return true
end

function ApplyAll()
    -- fall back to the default font when the saved one no longer works (file removed etc.)
    if DB.settings.font and not FontWorks(DB.settings.font) then
        Say(T("The saved font couldn't be loaded, so the default font is back: ") .. tostring(DB.settings.font))
        DB.settings.font = nil
    end
    FONT = DB.settings.font or STANDARD_TEXT_FONT
    FSIZE = DB.settings.fsize or 0
    ApplyScale(); ApplyFonts(); ApplyTheme()
end

-- widget helpers
local function SLabel(text, x, y, size)
    local fs = FS(sui, size or 13, "LEFT")
    fs:SetPoint("TOPLEFT", S, "TOPLEFT", x, y)
    fs:SetText(text)
    return fs
end

local function SButton(text, x, y, w, onClick)
    local b = CreateFrame("Button", nil, S, "UIPanelButtonTemplate")
    b:SetSize(w, 26); b:SetPoint("TOPLEFT", S, "TOPLEFT", x, y)
    b:SetText(text); b:SetScript("OnClick", onClick)
    RegFont(b:GetFontString(), 13, "")
    return b
end

local function SEdit(x, y, w, get, set)
    local eb = CreateFrame("EditBox", nil, S, "InputBoxTemplate")
    eb:SetAutoFocus(false); eb:SetSize(w, 24)
    eb:SetPoint("TOPLEFT", S, "TOPLEFT", x + 6, y)
    RegFont(eb, 13, "")
    eb:SetScript("OnEnterPressed", function(self) set(self:GetText()); self:ClearFocus() end)
    eb:SetScript("OnEscapePressed", function(self) self:SetText(get()); self:ClearFocus() end)
    function eb.Refresh() eb:SetText(get()) end
    S.edits[#S.edits + 1] = eb
    return eb
end

-- slider built without a template
local function SSlider(x, y, w, label, minV, maxV, step, fmt, get, set)
    local lab = SLabel(label, x, y, 13)
    local val = FS(sui, 13, "RIGHT")
    val:SetPoint("TOPRIGHT", S, "TOPLEFT", x + w, y)
    local sl = CreateFrame("Slider", nil, S)
    sl:SetOrientation("HORIZONTAL")
    sl:SetPoint("TOPLEFT", S, "TOPLEFT", x, y - 22)
    sl:SetSize(w, 16)
    local track = sl:CreateTexture(nil, "BACKGROUND")
    track:SetPoint("LEFT"); track:SetPoint("RIGHT"); track:SetHeight(4)
    track:SetColorTexture(1, 1, 1, 0.28)
    sl:SetThumbTexture(WHITE)
    local th = sl:GetThumbTexture()
    th:SetSize(12, 18); th:SetVertexColor(1, 0.82, 0)
    sl:SetMinMaxValues(minV, maxV)
    sl:SetValueStep(step)
    sl:SetObeyStepOnDrag(true)
    sl.silent = false
    local isInt = string.find(fmt, "%%d") ~= nil -- %d only takes integers, so round
    local function Show(v)
        if isInt then v = math.floor(v + 0.5) end
        val:SetText(string.format(fmt, v))
    end
    sl:SetScript("OnValueChanged", function(self, v)
        v = math.floor(v / step + 0.5) * step
        if isInt then v = math.floor(v + 0.5) end
        Show(v)
        if not self.silent then set(v) end
    end)
    function sl.Refresh()
        sl.silent = true
        local v = get()
        sl:SetValue(v)
        Show(v)
        sl.silent = false
    end
    S.sliders[#S.sliders + 1] = sl
    return sl
end

local function ParseList(text)
    local nums = {}
    for n in string.gmatch(text or "", "%d+") do
        local v = tonumber(n)
        if v and v > 0 then nums[#nums + 1] = v end
    end
    if #nums == 0 then return nil end
    table.sort(nums)
    return nums
end
local function FormatList(list)
    local parts = {}
    for i = #list, 1, -1 do parts[#parts + 1] = tostring(list[i]) end
    return table.concat(parts, ", ")
end

-- ===== left: alerts =====
SLabel(T("|cffffd100Alerts|r"), 24, -40, 16)
S.alertBtn = SButton("", 24, -66, 150, function()
    DB.settings.alertsOff = not DB.settings.alertsOff
    UpdateAlertButton(); S.Refresh(); pcall(CheckReminders)
end)

SLabel(T("Alerts for events you attend (N minutes before, comma-separated)"), 24, -108)
S.leadEdit = SEdit(24, -130, 220, function() return FormatList(Lead()) end, function(t)
    local l = ParseList(t)
    if l then DB.settings.lead = l else Say(T("Enter numbers, e.g. 60, 10")) end
    S.Refresh()
end)

SLabel(T("Alerts for unanswered events (N minutes before)"), 24, -172)
S.nagEdit = SEdit(24, -194, 220, function() return FormatList(Nag()) end, function(t)
    local l = ParseList(t)
    if l then DB.settings.nag = l else Say(T("Enter numbers, e.g. 1440, 180")) end
    S.Refresh()
end)

SLabel(T("Repeat unanswered-event alerts (every N minutes, 0 = off)"), 24, -236)
S.repeatEdit = SEdit(24, -258, 100, function() return tostring(DB.settings.repeatMin or 0) end, function(t)
    local v = tonumber(t)
    if v and v >= 0 then DB.settings.repeatMin = math.floor(v) else Say(T("Enter a number of 0 or more.")) end
    S.Refresh()
end)

S.secSlider = SSlider(24, -308, 370, T("Alert display time"), 5, 30, 1, T("%ds"),
    function() return DB.settings.alertSecs or 12 end,
    function(v) DB.settings.alertSecs = v end)

SLabel(T("Alert sound"), 24, -370)
S.soundList = MakeListBox(S, 240, 5, 22)
S.soundList:SetPoint("TOPLEFT", S, "TOPLEFT", 24, -392)
S.soundItems = {}
for _, so in ipairs(SOUNDS) do S.soundItems[#S.soundItems + 1] = { text = so.name, value = so.key } end
S.soundList.onSelect = function(key)
    DB.settings.soundKey = key
    PlayKey(key) -- play it right when picked
    S.Refresh()
end
local testStep = 0
local function TestAlert()
    testStep = testStep % 4 + 1
    local styles = {
        { 1, "pending", T("Mythic") }, { 2, "accept", T("Heroic") }, { 3, "pending", T("Normal") }, { 0, "tentative", T("Tentative / unknown difficulty") },
    }
    local st = styles[testStep]
    Notify(st[2], st[1] > 0 and T("Test alert") or (T("Test alert (") .. st[3] .. ")"),
        T("Each press cycles the difficulty colors.\nLeft-click: open calendar · right-click: close"), nil, st[1])
end
S.TestAlert = TestAlert
S.testBtn = SButton(T("Test alert"), 272, -392, 130, TestAlert)

-- ===== right: display =====
SLabel(T("|cffffd100Display|r"), 440, -40, 16)
S.scaleSlider = SSlider(440, -70, 370, T("UI scale"), 0.6, 2.0, 0.05, "%.2f",
    function() return DB.settings.scale or 1 end,
    function(v) DB.settings.scale = v; ApplyScale() end)
S.fsizeSlider = SSlider(440, -122, 370, T("Font size offset"), -2, 6, 1, "%d",
    function() return DB.settings.fsize or 0 end,
    function(v) DB.settings.fsize = v; FSIZE = v; ApplyFonts() end)

SLabel(T("UI font"), 440, -178)
S.fontList = MakeListBox(S, 370, 4, 22)
S.fontList:SetPoint("TOPLEFT", S, "TOPLEFT", 440, -200)
S.fontList.onSelect = function(path)
    SetFontPath(path ~= STANDARD_TEXT_FONT and path or nil)
    S.Refresh()
end

SLabel(T("Custom font file path (empty = default, Enter to apply)"), 440, -300)
S.fontEdit = SEdit(440, -322, 370, function() return DB.settings.font or "" end, function(t)
    SetFontPath(t)
    S.Refresh()
end)

SLabel(T("Background color"), 440, -364)
S.swatches = {}
for i, p in ipairs(BG_PRESETS) do
    local row, col = math.floor((i - 1) / 4), (i - 1) % 4
    local b = CreateFrame("Button", nil, S)
    b:SetSize(90, 30); b:SetPoint("TOPLEFT", S, "TOPLEFT", 440 + col * 96, -386 - row * 36)
    local e = b:CreateTexture(nil, "BACKGROUND")      -- selection border
    e:SetPoint("TOPLEFT", -2, 2); e:SetPoint("BOTTOMRIGHT", 2, -2); e:SetColorTexture(0.35, 0.35, 0.35, 1)
    local t = b:CreateTexture(nil, "BORDER")          -- the actual color for the name
    t:SetAllPoints(); t:SetColorTexture(p[2], p[3], p[4], 1)
    b.edge = e
    b:SetHighlightTexture(WHITE); b:GetHighlightTexture():SetVertexColor(1, 1, 1, 0.2)
    local name = FS(b, 13, "CENTER"); name:SetPoint("CENTER"); name:SetText(p[1])
    b:SetScript("OnClick", function()
        local c = BgMut()
        c[1], c[2], c[3] = p[2] * BG_DARKEN, p[3] * BG_DARKEN, p[4] * BG_DARKEN
        DB.settings.bgPreset = i
        ApplyTheme(); S.Refresh()
    end)
    S.swatches[i] = b
end
S.aSlider = SSlider(440, -466, 370, T("Background opacity"), 50, 100, 1, "%d%%",
    function() return math.floor(Cl(BgColor()[4] or 0.97) * 100 + 0.5) end,
    function(v) BgMut()[4] = v / 100; ApplyTheme() end)

-- ===== alert style (preview) =====
SLabel(T("|cffffd100Alert style (preview)|r"), 24, -526, 16)
S.styleBtns = {}
for i, key in ipairs(ALERT_ORDER) do
    S.styleBtns[i] = SButton(ALERT_STYLES[key].name, 24 + (i - 1) * 104, -554, 98, function()
        DB.settings.alertStyle = key
        S.Refresh()
    end)
end
local pvDiff, pvKind = 1, 1 -- difficulties / response states used by the preview
local PV_DIFFS = { { 1, T("Mythic") }, { 2, T("Heroic") }, { 3, T("Normal") }, { 0, T("Unknown difficulty (gray)") } }
local PV_KINDS = { { "pending", T("Needs reply") }, { "accept", T("Attending") }, { "tentative", T("Tentative (gray)") } }
S.pvDiffBtn = SButton("", 440, -554, 200, function() pvDiff = pvDiff % #PV_DIFFS + 1; S.Refresh() end)
S.pvKindBtn = SButton("", 648, -554, 160, function() pvKind = pvKind % #PV_KINDS + 1; S.Refresh() end)

local preview = MakeAlert(S, nil, false)
preview:SetPoint("TOP", S, "TOP", 0, -596)
S.preview = preview
preview.t0 = GetTime()
preview:SetScript("OnUpdate", function(self) -- the time-left bar moves in the preview too
    local t = (GetTime() - self.t0) % 6
    self.timer:SetWidth(math.max(1, self.st.w * (1 - t / 6)))
end)

local function RefreshPreview()
    local key = DB.settings.alertStyle or "modern"
    local dsel, ksel = PV_DIFFS[pvDiff], PV_KINDS[pvKind]
    local color, dname = AlertColor(ksel[1], nil, dsel[1])
    preview:Layout(key)
    preview:Fill({ kind = ksel[1], color = color, title = AlertTitle(color, dname, T("Starting soon (in 50m)")),
                   text = T("11/2 20:00 Tuesday raid (Mythic)\nAttending: CharacterA, CharacterB") })
    S.pvDiffBtn:SetText(T("Preview difficulty: ") .. dsel[2])
    S.pvKindBtn:SetText(T("Status: ") .. ksel[2])
    for i, k in ipairs(ALERT_ORDER) do
        S.styleBtns[i]:SetText((k == key and "|cffffd100● |r" or "") .. ALERT_STYLES[k].name)
    end
end
S.RefreshPreview = RefreshPreview

local function ResetSettings()
    for _, k in ipairs({ "scale", "fsize", "font", "bg", "bgPreset", "lead", "nag", "repeatMin", "alertSecs",
                         "alertStyle", "soundKey", "sound" }) do
        DB.settings[k] = nil
    end
    ApplyAll(); S.Refresh(); UpdateAlertButton()
    Say(T("Settings reset to defaults."))
end
-- ===== presets =====
SLabel(T("|cffffd100Raid presets|r"), 24, -716, 16)
local function PresetToggle(key, x, w, onText, offText)
    local b = SButton("", x, -744, w, function()
        -- on (nil) <-> off (false). ('x and nil or false' would always give false)
        if DB.settings[key] == false then DB.settings[key] = nil else DB.settings[key] = false end
        S.Refresh()
        if PR.M and PR.M:IsShown() then PR.M.Refresh() end
    end)
    b.key, b.onText, b.offText = key, onText, offText
    S.presetBtns = S.presetBtns or {}
    S.presetBtns[#S.presetBtns + 1] = b
    return b
end
PresetToggle("presetTpl", 24, 250, T("Save event template too: |cff4ee88aOn|r"), T("Save event template too: |cffff6060Off|r"))
PresetToggle("presetBench", 282, 250, T("Split main/bench: |cff4ee88aOn|r"), T("Split main/bench: |cffff6060Off|r"))
PresetToggle("presetTent", 540, 270, T("Roster saves: |cff4ee88aAccepted + Tentative|r"), T("Roster saves: |cffffd100Accepted only|r"))
SLabel(T("|cff9a9aa8Event template = title, raid, difficulty, time, description. Picking a preset for a new event fills them in. ")
    .. T("With main/bench split you can invite 'main only' or 'everyone'.|r"), 24, -778, 11):SetWidth(790)
SButton(T("Open preset manager"), 24, -798, 170, function() PR.OpenManager() end)

-- ===== calendar display =====
SLabel(T("|cffffd100Calendar display|r"), 24, -834, 16)
-- the game's own entries, each on/off (all off by default)
S.kindBtns = {}
for i, k in ipairs({ { "holidays", T("Festivals") }, { "showWeekly", T("Weekly events") },
                     { "showRaid", T("Raid schedule") }, { "raidWeek", T("Raid week counter"), true } }) do
    local key, label, defaultOn = k[1], k[2], k[3]
    local b = SButton("", 24 + ((i - 1) % 2) * 396, -862 - math.floor((i - 1) / 2) * 32, 388, function()
        if defaultOn then -- on unless turned off
            if DB.settings[key] == false then DB.settings[key] = nil else DB.settings[key] = false end
        else
            DB.settings[key] = not DB.settings[key] or nil
            if DB.settings[key] then f.EnableGameFilters(key) end
        end
        S.Refresh()
        if f:IsShown() then Refresh() end
    end)
    b.key, b.label, b.defaultOn = key, label, defaultOn
    b:SetScript("OnEnter", function(self)
        if not self.tip then return end
        GameTooltip:SetOwner(self, "ANCHOR_TOP"); GameTooltip:AddLine(self.tip, 1, 1, 1, true); GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    S.kindBtns[#S.kindBtns + 1] = b
end
-- simple view: ribbons only as thin color lines (names in the day list and the tooltip)
S.simpleBtn = SButton("", 24, -926, 388, function()
    if DB.settings.ribbonSimple then DB.settings.ribbonSimple = nil else DB.settings.ribbonSimple = true end
    S.Refresh()
    if f:IsShown() then Refresh() end
end)
S.simpleBtn:HookScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_TOP")
    GameTooltip:AddLine(T("Simple ribbons"), 1, 0.82, 0)
    GameTooltip:AddLine(T("Show the game's entries only as thin color lines. Their names stay in the day list and when you hover a day."), 1, 1, 1, true)
    GameTooltip:Show()
end)
S.simpleBtn:HookScript("OnLeave", function() GameTooltip:Hide() end)

SButton(T("Reset to defaults"), 24, -976, 170, ResetSettings)
-- language: auto (game client) -> 한국어 -> English; applies after /reload
S.langBtn = SButton("", 210, -976, 250, function()
    local cur = DB.settings.lang
    DB.settings.lang = (cur == nil and "ko") or (cur == "ko" and "en") or nil
    S.Refresh()
    StaticPopup_Show("WARBANDCAL_RELOAD")
end)
StaticPopupDialogs["WARBANDCAL_RELOAD"] = {
    text = T("The language changes after reloading the UI. Reload now?"),
    button1 = T("Reload"), button2 = T("Later"),
    OnAccept = function() ReloadUI() end,
    timeout = 0, whileDead = true, hideOnEscape = true,
}
SButton(T("Close"), 690, -976, 120, function() S:Hide() end)

function S.Refresh()
    if not DB then return end
    S.alertBtn:SetText(DB.settings.alertsOff and T("Alerts: Off") or T("Alerts: On"))
    S.soundList:SetItems(S.soundItems, SoundKey())
    local cur, items, known = DB.settings.font or STANDARD_TEXT_FONT, {}, false
    for _, c in ipairs(FONT_CHOICES) do
        items[#items + 1] = { text = c.name .. "   |cff888888" .. c.path .. "|r", value = c.path }
        if c.path == cur then known = true end
    end
    if not known then items[#items + 1] = { text = T("Custom   |cff888888") .. cur .. "|r", value = cur } end
    S.fontList:SetItems(items, cur)
    for _, sl in ipairs(S.sliders) do sl.Refresh() end
    for _, eb in ipairs(S.edits) do eb.Refresh() end
    local sel = DB.settings.bgPreset or 1
    for i, b in ipairs(S.swatches) do
        if i == sel then b.edge:SetColorTexture(1, 0.82, 0, 1) else b.edge:SetColorTexture(0.35, 0.35, 0.35, 1) end
    end
    RefreshPreview()
    for _, b in ipairs(S.presetBtns or {}) do
        b:SetText(DB.settings[b.key] == false and b.offText or b.onText)
    end
    S.simpleBtn:SetText(T("Simple ribbons") .. ": " .. (DB.settings.ribbonSimple and T("|cff4ee88aOn|r") or T("|cffff6060Off|r")))
    for _, b in ipairs(S.kindBtns) do
        local on = b.defaultOn and (DB.settings[b.key] ~= false) or (not b.defaultOn and DB.settings[b.key])
        b:SetText(b.label .. ": " .. (on and T("|cff4ee88aShow|r") or T("|cffff6060Hide|r")))
        b.tip = b.key == "showWeekly" and T("PvP brawls, bonus events, timewalking")
            or b.key == "showRaid" and T("Raid opening day, raid reset days, your characters' lockouts ending")
            or b.key == "holidays" and T("Darkmoon Faire and holidays")
            or T("Weeks since the current raid opened, above the calendar")
    end
    local l = DB.settings.lang
    S.langBtn:SetText("Language / 언어: " .. ((l == "ko" and "한국어") or (l == "en" and "English")
        or ((GetLocale() == "koKR" and "자동 (한국어)") or "Auto (English)")))
end
S:SetScript("OnShow", function()
    local h = UIParent:GetHeight() or 1080
    S:SetScale(math.min(1, (h * 0.96) / 1022)) -- shrink the window on short screens so everything fits
    S.Refresh()
end)
end -- BuildSettings
BuildSettings()

function ToggleSettings() S:SetShown(not S:IsShown()) end

-- settings button in the header
local cfgBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
cfgBtn:SetSize(64, 28)
cfgBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X + 162, -38)
cfgBtn:SetText(T("Settings"))
cfgBtn:SetScript("OnClick", function() ToggleSettings() end)

-- register buttons/edit boxes so their font follows the settings
for _, w in ipairs({ prev, nextBtn, todayBtn, alertBtn, cfgBtn, pm.save, pm.del,
                     d.memoSave, d.memoDel, d.accept, d.tent, d.decline, d.invite, d.lock, d.delete }) do
    RegFont(w:GetFontString(), 13, "")
end

---------------------------------------------------------------------
-- Events / slash commands
---------------------------------------------------------------------
-- Opening the game calendar (minimap clock button, keybind, ...) opens Warband Calendar instead.
-- Which one opens is switched on the calendars themselves: "Blizzard calendar" in Warband Calendar's title bar,
-- and "Warband Calendar" above the Blizzard calendar. Shift + the game's button opens the Blizzard one once.
function f.UseBlizzardCalendar()
    DB.settings.replaceCal = false
    f:Hide()
    f.calBypass = true
    if ToggleCalendar then pcall(ToggleCalendar) else f.calBypass = false end
    Say(T("The game's calendar button now opens the Blizzard calendar. Use |cffffd100Warband Calendar|r above it to switch back."))
end
function f.UseWarbandCalendar()
    DB.settings.replaceCal = nil
    if CalendarFrame and CalendarFrame:IsShown() then HideUIPanel(CalendarFrame) end
    f:Show(); Refresh()
end
f.blizBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
f.blizBtn:SetSize(150, 20)
f.blizBtn:SetPoint("TOPRIGHT", f, "TOPRIGHT", -28, -2)     -- in the title bar, left of the close button
f.blizBtn:SetText(T("Blizzard calendar"))
f.blizBtn:SetScript("OnClick", function() f.UseBlizzardCalendar() end)
f.blizBtn:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT")
    GameTooltip:AddLine(T("Switch to the Blizzard calendar"), 1, 0.82, 0)
    GameTooltip:AddLine(T("The game's calendar button will open the Blizzard calendar. Switch back with the Warband Calendar button above it."), 1, 1, 1, true)
    GameTooltip:Show()
end)
f.blizBtn:SetScript("OnLeave", function() GameTooltip:Hide() end)

function f.HookGameCalendar()
    if f.calHooked or not CalendarFrame then return end
    f.calHooked = true
    -- the way back, sitting just above the Blizzard calendar
    f.wbBtn = CreateFrame("Button", nil, CalendarFrame, "UIPanelButtonTemplate")
    f.wbBtn:SetSize(170, 24)
    f.wbBtn:SetPoint("BOTTOMLEFT", CalendarFrame, "TOPLEFT", 0, 2)
    f.wbBtn:SetText(T("Warband Calendar"))
    f.wbBtn:SetScript("OnClick", function() f.UseWarbandCalendar() end)
    CalendarFrame:HookScript("OnShow", function(cal)
        if f.calBypass or IsShiftKeyDown() or not DB or DB.settings.replaceCal == false then
            f.calBypass = false
            return
        end
        cal:SetAlpha(0)                                   -- hide it on the next frame, without a flicker
        C_Timer.After(0, function() HideUIPanel(cal); cal:SetAlpha(1) end)
        if f:IsShown() then f:Hide() else f:Show(); Refresh() end
    end)
end
if EventUtil and EventUtil.ContinueOnAddOnLoaded then
    EventUtil.ContinueOnAddOnLoaded("Blizzard_Calendar", f.HookGameCalendar)
elseif Calendar_LoadUI then
    hooksecurefunc("Calendar_LoadUI", f.HookGameCalendar)
end
f.HookGameCalendar()

f:RegisterEvent("PLAYER_LOGIN")
f:RegisterEvent("CALENDAR_UPDATE_EVENT_LIST")
f:RegisterEvent("CALENDAR_UPDATE_EVENT")
f:RegisterEvent("CALENDAR_OPEN_EVENT")
f:RegisterEvent("CALENDAR_UPDATE_INVITE_LIST")
f:SetScript("OnEvent", function(self, event, arg1)
    if event == "ADDON_LOADED" then
        if arg1 == ADDON then
            WarbandCalendarDB = WarbandCalendarDB or {}
            DB = WarbandCalendarDB
            DB.chars = DB.chars or {}
            DB.info = DB.info or {}     -- event key → { label, diffId, etype }
            DB.roster = DB.roster or {} -- event key → { updated, list = { {n, c, s} } }
            DB.memos = DB.memos or {}   -- event key → my private note
            DB.holidays = DB.holidays or {} -- date key → { festival title, ... } (the game's own holidays)
            DB.logOv = DB.logOv or {}   -- event key → { label, diffId } manual log basis
            DB.seen = DB.seen or {}     -- unanswered events already announced
            DB.settings = DB.settings or {}
            DB.settings.fired = DB.settings.fired or {}
            for _, t in ipairs({ DB.info, DB.roster, DB.memos, DB.logOv }) do setmetatable(t, FALLBACK_MT) end
            ApplyAll()
            PlaceMinimapButton()
            UpdateMinimapDay()
            UpdateAlertButton()
        end
        return
    end
    if event == "PLAYER_LOGIN" then
        C_Calendar.OpenCalendar() -- CALENDAR_UPDATE_EVENT_LIST follows once loaded
        C_Timer.NewTicker(30, function() pcall(CheckReminders); UpdateMinimapDay() end) -- check reminders and refresh the date every 30 seconds
        return
    end
    if not DB then return end

    -- events opened by the background fill-in: read difficulty/invitees, then close
    if event == "CALENDAR_OPEN_EVENT" and busy then
        if not busy.opened then busy.opened = true; FinishEnrich() end
        return
    end

    -- always save the logged-in character's events, even with the window closed
    if event == "CALENDAR_UPDATE_EVENT_LIST" then
        pcall(Snapshot)
        pcall(CheckReminders)
        ProcessQueue()
    end

    if self:IsShown() then
        if event == "CALENDAR_UPDATE_EVENT_LIST" or event == "CALENDAR_UPDATE_EVENT" then Refresh() end
        if d:IsShown() and not d.stored then RenderDetail() end
    end
end)

f:SetScript("OnShow", function()
    C_Calendar.OpenCalendar()
    Refresh()
end)

SLASH_WARBANDCAL1 = "/wcal"
SlashCmdList["WARBANDCAL"] = function(msg)
    msg = msg or ""
    local cmd, arg = string.match(msg, "^(%S*)%s*(.-)$")
    if cmd == "alert" then
        if not DB then return end
        local sub, rest = string.match(arg, "^(%S*)%s*(.-)$")
        if sub == "test" then
            S.TestAlert()
        elseif sub == "sound" then
            DB.settings.soundKey = (SoundKey() == "OFF") and "READY_CHECK" or "OFF"
            Say(DB.settings.soundKey == "OFF" and T("Alert sound off") or T("Alert sound on"))
        elseif sub == "lead" then
            local nums = {}
            for n in string.gmatch(rest, "%d+") do nums[#nums + 1] = tonumber(n) end
            if #nums == 0 then Say(T("Usage: /wcal alert lead 60 10  (alert N minutes before start)")); return end
            table.sort(nums)
            DB.settings.lead = nums
            Say(T("Alerts before start: ") .. table.concat(nums, T(" min, ")) .. T(" min"))
        else
            DB.settings.alertsOff = not DB.settings.alertsOff
            Say(DB.settings.alertsOff and T("Alerts off") or T("Alerts on"))
        end
        UpdateAlertButton()
        pcall(CheckReminders)
        return
    end
    if cmd == "lang" or cmd == "language" or cmd == "언어" then
        local v = (arg or ""):lower()
        if v == "ko" or v == "kr" or v == "korean" or v == "한국어" then DB.settings.lang = "ko"
        elseif v == "en" or v == "english" or v == "영어" then DB.settings.lang = "en"
        elseif v == "auto" or v == "자동" then DB.settings.lang = nil
        else Say("/wcal lang ko | en | auto"); return end
        StaticPopup_Show("WARBANDCAL_RELOAD")
        return
    end
    if cmd == "preset" or cmd == "프리셋" then
        if DB then PR.OpenManager() end
        return
    end
    if cmd == "merge" then
        if not DB then return end
        DB.settings.mergeByTitle = not DB.settings.mergeByTitle
        Say(DB.settings.mergeByTitle and T("Events with the same title and time are merged (old behavior)") or T("Events are kept apart by event ID (default)"))
        if f:IsShown() then Refresh() end
        return
    end
    if cmd == "new" or cmd == "새일정" then
        d.OpenEditor("new")
        return
    end
    if cmd == "config" or cmd == "설정" then
        ToggleSettings()
        return
    end
    if cmd == "scale" then
        local v = tonumber(arg)
        if not DB or not v or v < 0.6 or v > 2 then Say(T("Usage: /wcal scale 1.2  (0.6 - 2.0)")); return end
        DB.settings.scale = v; ApplyScale(); S.Refresh(); Say(T("Scale ") .. v)
        return
    end
    if cmd == "minimap" then
        if not DB then return end
        DB.settings.mmHide = not DB.settings.mmHide
        PlaceMinimapButton()
        Say(DB.settings.mmHide and T("Minimap button hidden") or T("Minimap button shown"))
        return
    end
    if cmd == "info" then
        if not DB then return end
        for key, m in pairs(DB.info) do
            Say(string.format(T("%s => %s (difficulty ID %s)"), key, m.label or "-", tostring(m.diffId)))
        end
        return
    end
    if cmd == "chars" then
        if not DB then return end
        for key, c in pairs(DB.chars) do
            Say(string.format(T("%s - last synced %s"), key, c.updated and date("%m/%d %H:%M", c.updated) or "?"))
        end
        return
    end
    f:SetShown(not f:IsShown())
end

-- the ADDON_LOADED event has already fired (it started Main), so run its handler now
f:GetScript("OnEvent")(f, "ADDON_LOADED", ADDON)
end -- Main

local boot = CreateFrame("Frame")
boot:RegisterEvent("ADDON_LOADED")
boot:SetScript("OnEvent", function(self, _, name)
    if name ~= ADDON then return end
    self:UnregisterEvent("ADDON_LOADED")
    local saved = WarbandCalendarDB and WarbandCalendarDB.settings
    local pref = saved and saved.lang
    if pref == "ko" or pref == "en" then LANG = pref else LANG = (GetLocale() == "koKR") and "ko" or "en" end
    Main()
end)
