local ADDON = ...
local DB -- ADDON_LOADED 이후 WarbandCalendarDB (계정 공용 저장소)

---------------------------------------------------------------------
-- 레이아웃 / 테마 (크기는 /wcal scale 1.2 처럼 배율로도 조절 가능)
---------------------------------------------------------------------
local CELL_W, CELL_H = 108, 92
local GRID_X, GRID_Y = 16, -112
local PANEL_X = GRID_X + 7 * CELL_W + 14
local PANEL_W = 250
local SLOT_H = 34
local FRAME_W = PANEL_X + PANEL_W + 18
local FRAME_H = -GRID_Y + 6 * CELL_H + 22
local FONT = STANDARD_TEXT_FONT -- 설정에서 바꿀 수 있음
local FSIZE = 0                  -- 글자 크기 보정 (설정)
local FONT_REG = {}              -- 글꼴을 다시 적용할 글자들
local WHITE = "Interface\\Buttons\\WHITE8X8"
local WEEKDAYS = { "일", "월", "화", "수", "목", "금", "토" }

-- 글자: 외곽선 + 그림자로 어두운 배경에서도 또렷하게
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

-- 글자 크기/외곽선을 바꾸면서 설정(글꼴/크기 보정)도 유지
local function SetFS(fs, size, flags)
    if fs._reg then fs._reg.size, fs._reg.flags = size, flags end
    fs:SetFont(FONT, size + FSIZE, flags)
end

-- 달력 모양 아이콘: 위쪽 색 띠 + 아래에 날짜 숫자 (미니맵 버튼, 알림창에서 사용)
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

-- 목록에서 항목을 눌러 고르는 상자(스크롤 가능). lb:SetItems({ {text=, value=}, ... }, 선택된 값), lb.onSelect(value)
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

-- 달력 초대 일정만 표시 (공휴일, 레이드 초기화/귀속 등 기본 이벤트는 제외)
local ALLOWED = { PLAYER = true, GUILD_EVENT = true, COMMUNITY_EVENT = true }

-- 0 초대됨, 1 수락, 2 거절, 3 확정, 4 불참, 5 대기, 6 신청, 7 미신청, 8 미정
local STATUS = { [0] = "초대됨", "수락", "거절", "확정", "불참", "대기", "신청", "미신청", "미정" }

-- 수락 = 초록, 거절 = 빨강, 미정 = 주황, 응답 없음 = 회색
-- 눈이 덜 아프도록 채도를 낮춘 응답 색 (PC 프로그램·폰과 같은 값)
local KIND_HEX = { accept = "6fdc8c", decline = "f07272", tentative = "f5a855", pending = "c9cdd8" }
-- 내 캐릭터 중 하나라도 수락했으면 수락, 아니면 미정, 아직 응답할 캐릭터가 있으면 응답 없음, 전부 거절일 때만 거절
local KIND_RANK = { decline = 0, pending = 1, tentative = 2, accept = 3 }
local function Kind(s)
    if s == 1 or s == 3 or s == 6 then return "accept" end
    if s == 2 or s == 4 then return "decline" end
    if s == 8 or s == 5 then return "tentative" end
    return "pending"
end
local function Paint(text, kind) return "|cff" .. KIND_HEX[kind] .. text .. "|r" end

-- 일정 제목/장소의 난이도 → 아이템 등급 색상
local NEUTRAL = { 0.35, 0.35, 0.42 }
local DIFFICULTY = {
    { name = "신화", keys = { "신화", "mythic" }, color = { 1.00, 0.50, 0.00 }, wcl = 5, size = 20 }, -- 전설
    { name = "영웅", keys = { "영웅", "heroic" }, color = { 0.64, 0.21, 0.93 }, wcl = 4, size = 30 }, -- 영웅
    { name = "일반", keys = { "일반", "normal" }, color = { 0.00, 0.44, 0.87 }, wcl = 3, size = 30 }, -- 희귀
}
-- 공격대/던전 난이도 ID → DIFFICULTY 순번 (1 신화, 2 영웅, 3 일반)
local DIFF_BY_ID = { [16] = 1, [23] = 1, [8] = 1, [15] = 2, [2] = 2, [14] = 3, [1] = 3 }
local TYPE_NAMES = { [0] = "공격대", [1] = "던전", [2] = "PvP", [3] = "모임", [4] = "기타" }
local ROLE_NAMES = { T = "탱", H = "힐", D = "딜" }
-- 역할 이름 색: 탱 = 파랑, 힐 = 초록, 딜 = 빨강
local ROLE_HEX = { T = "4da6ff", H = "4dff6e", D = "ff5555" }
local function RoleText(code)
    if not ROLE_NAMES[code] then return "" end
    return "|cff" .. ROLE_HEX[code] .. ROLE_NAMES[code] .. "|r"
end
-- 공격대에 직업별로 최소 1명은 있어야 함 (리테일 13개 직업)
local ALL_CLASSES = { "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST", "DEATHKNIGHT", "SHAMAN",
    "MAGE", "WARLOCK", "MONK", "DRUID", "DEMONHUNTER", "EVOKER" }

---------------------------------------------------------------------
-- 유틸
---------------------------------------------------------------------
local function DiffIndexByText(text)
    local t = string.lower(text or "")
    for i, d in ipairs(DIFFICULTY) do
        for _, k in ipairs(d.keys) do
            if string.find(t, k, 1, true) then return i end
        end
    end
end

-- 1순위: 일정에 지정한 공격대/던전의 난이도 ID, 2순위: '맹독심연 (신화)' 같은 표기, 3순위: 일정 제목
local function DiffIndex(meta, title)
    if meta then
        local idx = meta.diffId and DIFF_BY_ID[meta.diffId]
        if idx then return idx end
        idx = DiffIndexByText(meta.label)
        if idx then return idx end
    end
    return DiffIndexByText(title)
end

-- 로그 점수 기준(레이드 + 난이도) 관련 보조 함수 모음
local LG = {}
-- 공대 프리셋 (아래 '프리셋' 부분에서 채움)
local PR = {}

-- '맹독심연 (신화)' → '맹독심연'
function LG.RaidBase(label)
    local s = string.gsub(label or "", "%b()", "")
    return (string.gsub(s, "^%s*(.-)%s*$", "%1"))
end

-- 공대장이 제목과 레이드 입구를 다르게 지정했을 때 쓰는 '로그 기준' 수동 지정
-- DB.logOv[일정키] = { label = "맹독심연 (신화)", diffId = 16 }
function LG.Ov(key)
    return (DB and key) and DB.logOv[key] or nil
end

-- 난이도 순번과, 그것이 수동 지정에서 나왔는지 여부
function LG.Diff(key, meta, title)
    local ov = LG.Ov(key)
    if ov then
        local idx = (ov.diffId and DIFF_BY_ID[ov.diffId]) or DiffIndexByText(ov.label)
        if idx then return idx, true end
    end
    return DiffIndex(meta, title), false
end

-- 장소(레이드 입구)와 제목이 서로 다른 난이도를 가리키면 (장소쪽, 제목쪽) 을 돌려줌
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

-- 일정 키: 날짜|시간|제목 (+ 일정 ID가 있으면 |#ID). 같은 날·같은 시간·같은 제목의 일정도 ID로 구분해요.
local function EventKey(dateKey, hour, minute, title, id)
    local k = string.format("%s|%02d:%02d|%s", dateKey, hour, minute, title or "")
    if id then k = k .. "|#" .. id end
    return k
end
local function BaseKey(key) return (string.gsub(key or "", "|#%d+$", "")) end
-- 예전에 ID 없이 저장된 정보도 읽히도록: ID 키가 없으면 기본 키로 대신 찾음
local FALLBACK_MT = { __index = function(t, k)
    if type(k) == "string" then
        local b = string.gsub(k, "|#%d+$", "")
        if b ~= k then return rawget(t, b) end
    end
end }

-- 이름에 서버가 없으면 접속 중인 캐릭터의 서버를 붙여 'Name-Realm'으로 통일
local function FullName(name)
    if not name then return nil end
    if string.find(name, "-", 1, true) then return name end
    local realm = (GetNormalizedRealmName and GetNormalizedRealmName()) or GetRealmName() or ""
    return name .. "-" .. realm
end

local function MyKey() return (UnitName("player") or "?") .. "-" .. (GetRealmName() or "?") end

-- 로그 점수 색 (Warcraft Logs 색상표)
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
-- 점수를 받아 온 레이드 목록: { [존ID] = "맹독심연" }
function LG.Zones() return WarbandCalendarScores and WarbandCalendarScores.zones or nil end
-- 가장 많이 받아 온 레이드(다른 레이드 점수로 대신 보여줄 때 기준)
function LG.MainZone() return WarbandCalendarScores and WarbandCalendarScores.main or nil end

-- 일정의 장소 이름('맹독심연 (신화)')에 맞는 존 ID 찾기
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

-- 제목에 장소와 다른 레이드 이름이 적혀 있으면 (장소 이름, 제목 속 이름) 을 돌려줌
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

-- 한 사람의 점수 한 칸 고르기 → 점수, 쓰인 존ID, 다른 레이드로 대신했는지
function LG.Score(sc, wd, zoneId)
    if not sc or not wd then return nil end
    local z = sc.z
    if not z then return sc[wd], nil, false end -- 레이드 구분이 없던 예전 형식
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

local function Say(msg) print("|cffffd100[Warband Calendar]|r " .. msg) end

local SetMemo -- forward declaration (달력 오른쪽 패널/상세 창이 같이 사용)
local ToggleSettings -- forward declaration (아래 '설정 창'에서 정의)
local CheckReminders -- forward declaration (아래 '알림'에서 정의)
local QueueEvent -- forward declaration (아래 '백그라운드 보강'에서 정의)
local PENDING = {} -- 방금 누른 응답(서버 반영 전까지 화면에 유지): [일정키] = { status, expires }

---------------------------------------------------------------------
-- 데이터: 접속한 캐릭터의 달력을 계정 공용 저장소에 스냅샷으로 저장
---------------------------------------------------------------------
local function SnapshotMonth(char, offset, isMe)
    local mi = C_Calendar.GetMonthInfo(offset)
    if not mi then return end

    local total, found = 0, {}
    for day = 1, mi.numDays do
        local n = C_Calendar.GetNumDayEvents(offset, day)
        total = total + n
        for i = 1, n do
            local ev = C_Calendar.GetDayEvent(offset, day, i)
            if ev and ALLOWED[ev.calendarType] and ev.startTime then
                local title = ev.title or ""
                local status = ev.inviteStatus
                local key = EventKey(DateKey(mi.year, mi.month, day), ev.startTime.hour, ev.startTime.minute, title, ev.eventID)
                local p = PENDING[key]
                if p then -- 방금 응답했는데 아직 옛 상태가 읽히면 화면은 새 상태 유지
                    if status == p.status or GetTime() > p.expires then PENDING[key] = nil else status = p.status end
                end
                found[day] = found[day] or {}
                tinsert(found[day], {
                    title = title,
                    hour = ev.startTime.hour, minute = ev.startTime.minute,
                    status = status, ctype = ev.calendarType, locked = ev.isLocked and true or nil, id = ev.eventID,
                })
                if ev.eventType == 0 or ev.eventType == 1 then -- 공격대, 던전
                    QueueEvent(offset, day, i, key)
                end
            end
        end
    end
    -- 기본 이벤트(공휴일 등)까지 합쳐 0개면 아직 로드 전인 달 → 덮어쓰지 않음
    if total == 0 then return end
    for day = 1, mi.numDays do
        char.events[DateKey(mi.year, mi.month, day)] = found[day]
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

-- 같은 날의 일정 하나를 알맞은 묶음에 넣음. 일정 ID가 다르면 제목·시간이 같아도 다른 일정으로 취급
local function Group(list, byBase, dk, e, init)
    local eid = e.id
    if DB and DB.settings and DB.settings.mergeByTitle then eid = nil end -- /wcal merge: 제목+시간이 같으면 하나로 합침
    local base = EventKey(dk, e.hour, e.minute, e.title)
    local groups = byBase[base]
    if not groups then groups = {}; byBase[base] = groups end
    local m2
    if eid then
        for _, g in ipairs(groups) do if g.id == eid then m2 = g; break end end
        if not m2 then for _, g in ipairs(groups) do if not g.id then m2 = g; break end end end -- 예전 저장분과 합침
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

-- 겹침/중복 표시: overlap = 같은 시간의 일정 수, dupN/dupIdx = 제목과 시간이 같은 일정이 여럿일 때 번호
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

-- 하루치 일정: 모든 캐릭터의 스냅샷을 합침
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

-- 제목이 같은 일정이 여러 개면 #번호를 붙여서 구분해 보여줌
local function DispTitle(ev) return ev.title .. (ev.dupIdx and (" #" .. ev.dupIdx) or "") end

-- 같은 시간의 다른 일정 안내 문구 (없으면 "")
local function OverlapText(y, m, d, hour, minute, key)
    local n = 0
    for _, e in ipairs(GetDay(y, m, d)) do
        if e.hour == hour and e.minute == minute and e.key ~= key then n = n + 1 end
    end
    if n == 0 then return "" end
    return "|cffff9f1a[겹침]|r |cffffcc88같은 시간에 일정이 " .. n .. "개 더 있어요|r"
end

-- 내 캐릭터들의 응답 중 가장 '적극적인' 것 (수락 > 미정 > 거절 > 응답 없음)
local function MyKind(ev)
    local best = (#ev.chars > 0) and "decline" or "pending"
    for _, c in ipairs(ev.chars) do
        local k = Kind(c.status)
        if KIND_RANK[k] > KIND_RANK[best] then best = k end
    end
    return best
end

-- 수락한 캐릭터 이름(직업 색상). 여러 명이면 첫 캐릭터 + N
local function AcceptedLine(ev)
    local acc = {}
    for _, c in ipairs(ev.chars) do
        if Kind(c.status) == "accept" then acc[#acc + 1] = c end
    end
    if #acc == 0 then return "|cff999999미수락|r" end
    local s = ColoredName(acc[1].name, acc[1].class)
    if #acc > 1 then s = s .. " +" .. (#acc - 1) end
    return s
end

-- 패널용: 모든 캐릭터. 수락/미정/거절은 상태 색, 이름은 직업 색
-- 내 캐릭터 목록: 수락한 캐릭터를 맨 앞에 (수락 → 미정 → 응답 전 → 거절 순, 같은 순위는 원래 순서)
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

-- 참가자 명단에서 수락(수락/확정/신청)한 인원 수
local function AcceptedCount(key)
    local r = DB and DB.roster[key]
    if not r then return nil end
    local n = 0
    for _, p in ipairs(r.list) do
        if Kind(p.s) == "accept" then n = n + 1 end
    end
    return n
end

-- 난이도별 목표 인원 (신화 20, 영웅/일반 30). 공격대 일정이 아니면 nil
local function TargetSize(ev)
    local idx = DB and LG.Diff(ev.key, DB.info[ev.key], ev.title)
    return idx and DIFFICULTY[idx].size or nil
end

---------------------------------------------------------------------
-- 메인 프레임
---------------------------------------------------------------------
local f = CreateFrame("Frame", "WarbandCalendarFrame", UIParent, "BasicFrameTemplateWithInset")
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
if f.SetTitle then f:SetTitle("Warband Calendar") elseif f.TitleText then f.TitleText:SetText("Warband Calendar") end
tinsert(UISpecialFrames, "WarbandCalendarFrame") -- ESC로 닫기

-- 어두운 불투명 배경 (가시성)
-- (템플릿의 기본 Inset 프레임보다 나중에 만든 자식 프레임이라 그 위에 그려짐)
local bgFrame = CreateFrame("Frame", nil, f)
bgFrame:SetPoint("TOPLEFT", f, "TOPLEFT", 6, -26)
bgFrame:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -6, 6)
local bgDark = bgFrame:CreateTexture(nil, "BACKGROUND")
bgDark:SetAllPoints()
bgDark:SetColorTexture(0.03, 0.03, 0.05, 0.97)

-- 글자(FontString)는 배경 프레임 '위'에 그려지도록 별도 프레임에 둠
-- (부모 프레임의 글자는 자식 프레임인 배경 아래에 깔려서 보이지 않음)
local ui = CreateFrame("Frame", nil, f)
ui:SetAllPoints()
if f.Inset then f.Inset:Hide() end

local viewMonth, viewYear, selDay
local selKey -- 오른쪽 패널에서 선택한 일정의 키

local Refresh -- forward declarations
local OpenDetail

local function GoToday()
    local t = C_DateAndTime.GetCurrentCalendarTime()
    viewMonth, viewYear, selDay = t.month, t.year, t.monthDay
end

---------------------------------------------------------------------
-- 헤더 (이전/다음 달, 제목, 오늘)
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

local todayBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
todayBtn:SetSize(64, 28); todayBtn:SetText("오늘")
todayBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X, -38)
todayBtn:SetScript("OnClick", function() GoToday(); Refresh() end)

for i, name in ipairs(WEEKDAYS) do
    local fs = FS(ui, 15, "CENTER")
    fs:SetPoint("TOP", f, "TOPLEFT", GRID_X + (i - 1) * CELL_W + CELL_W / 2, -84)
    fs:SetText(name)
    if i == 1 then fs:SetTextColor(1, 0.35, 0.35) elseif i == 7 then fs:SetTextColor(0.45, 0.65, 1) else fs:SetTextColor(1, 0.82, 0) end
end

---------------------------------------------------------------------
-- 날짜 칸 42개 (칸마다 일정 슬롯 2개: 난이도 색 배경 + 시간/제목(응답 색) + 수락 캐릭터)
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

    c.slots = {}
    for j = 1, 2 do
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
        s.lock:SetText("|cffffd100잠김|r"); s.lock:Hide()
        s.warn = FS(c, 10, "RIGHT")
        s.warn:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, y - 19)
        s.warn:SetText("|cffff9f1a겹침|r"); s.warn:Hide()
        s.name = FS(c, 12, "LEFT")
        s.name:SetPoint("TOPLEFT", c, "TOPLEFT", 4, y - 18)
        s.name:SetWidth(CELL_W - 10); s.name:SetWordWrap(false)
        c.slots[j] = s
    end

    c:SetScript("OnClick", function(self) selDay = self.day; Refresh() end)
    cells[i] = c
end

---------------------------------------------------------------------
-- 오른쪽 패널 (선택한 날짜의 일정 목록)
---------------------------------------------------------------------
-- 오른쪽 패널: 탭(선택한 날 / 다가오는 일정) + 카드형 목록
-- (지역 변수 수 제한 때문에 함수 안에서 만들고, 필요한 것만 f 에 달아 둠)
f.panelMode = "day"
local panelTitle = FS(ui, 16, "LEFT")
panelTitle:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + 2, -80)
panelTitle:SetWidth(PANEL_W - 132); panelTitle:SetWordWrap(false)

;(function()
    local ROW_H, GAP, LIST_Y = 46, 4, -108   -- ROW_H = 셋째 줄(내 캐릭터) 없을 때의 높이
    local DAY_ROWS = 5                       -- 선택한 날: 메모 칸 위까지 들어가는 만큼만 보여줌
    local DAY_BOTTOM = -360                  -- 선택한 날 목록이 내려올 수 있는 한계 (아래는 메모 칸)
    local UP_H = 466                         -- 다가오는 일정: 범례 위까지 스크롤

    -- 탭: 납작한 버튼 + 고른 쪽 아래 금색 줄
    f.tabs = {}
    local tw = math.floor((PANEL_W - 4) / 2)
    for i, tb in ipairs({ { m = "day", s = "선택한 날" }, { m = "up", s = "다가오는 일정" } }) do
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
            -- 다른 날(또는 다른 달)의 일정 → 그 날짜로 옮긴 뒤 연다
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

    -- 카드 한 줄: 왼쪽 난이도 색 띠 | (날짜) | 시간·제목 / 난이도·인원·수락 캐릭터 | 남은 시간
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
        -- 오른쪽 작은 표시: 잠김 / 겹침 / 메모
        local tags = {}
        if ev.locked then tags[#tags + 1] = "|cffffd100잠김|r" end
        if ev.overlap then tags[#tags + 1] = "|cffff9f1a겹침|r" end
        if DB.memos[ev.key] then tags[#tags + 1] = "|cff66ccff메모|r" end
        r.tag:SetText(table.concat(tags, " "))
        -- 남은 시간 (다가오는 일정만)
        local when = ""
        if mode == "up" and ev.ts then
            local mins = math.floor((ev.ts - time()) / 60 + 0.5)
            if mins <= 0 then when = "|cff6fdc8c진행 중|r"
            elseif mins < 60 then when = "|cffff9f1a" .. mins .. "분 후|r"
            elseif mins < 1440 then when = math.floor(mins / 60) .. "시간 후"
            else when = math.floor(mins / 1440) .. "일 후" end
        end
        r.when:SetText(when)
        local tagW = (#tags > 0) and (#tags * 26 + 4) or 0
        local whenW = (when ~= "") and 54 or 0
        r.a:ClearAllPoints(); r.a:SetPoint("TOPLEFT", x, -7); r.a:SetWidth(r.w - x - 8 - tagW)
        r.b:ClearAllPoints(); r.b:SetPoint("TOPLEFT", x, -27); r.b:SetWidth(r.w - x - 8 - whenW)
        r.a:SetText(string.format("|cffd0d0d8%02d:%02d|r  ", ev.hour, ev.minute) .. Paint(DispTitle(ev), MyKind(ev)))
        -- 둘째 줄: 난이도 · 공대 수락 인원/목표 인원
        local parts = {}
        local idx = LG.Diff(ev.key, DB.info[ev.key], ev.title)
        if idx then parts[#parts + 1] = "|cff" .. DiffHex(idx) .. DIFFICULTY[idx].name .. "|r" end
        local tgt, acc = TargetSize(ev), AcceptedCount(ev.key)
        if tgt and acc then
            parts[#parts + 1] = string.format("|cffb0b0b8공대 수락|r |cff%s%d/%d|r", acc >= tgt and "6fdc8c" or "f5a855", acc, tgt)
        elseif acc then
            parts[#parts + 1] = string.format("|cffb0b0b8공대 수락|r %d명", acc)
        end
        r.b:SetText(table.concat(parts, "   "))
        -- 셋째 줄: 이 일정에 초대된 내 캐릭터와 각자의 응답 (예: 수도잠탱이(확정) 기사잠탱이(초대됨))
        r.c:ClearAllPoints(); r.c:SetPoint("TOPLEFT", x, -45); r.c:SetWidth(r.w - x - 8)
        r.c:SetText(AllCharsLine(ev))
        local lines = ((r.c:GetStringHeight() or 0) > 17) and 2 or 1
        local h = ROW_H + 2 + lines * 15
        r:SetHeight(h)
        r:Show()
        return h
    end

    -- 선택한 날: 고정 5칸
    f.dayRows = {}
    for j = 1, DAY_ROWS do
        local r = MakeRow(f, PANEL_W)
        r:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, LIST_Y - (j - 1) * (ROW_H + GAP))
        f.dayRows[j] = r
    end

    -- 다가오는 일정: 마우스 휠로 스크롤되는 목록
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
    f.upMore:SetText("|cff9a9aa8▼ 휠로 더 보기|r"); f.upMore:Hide()
    f.upEmpty = FS(ui, 13, "CENTER")
    f.upEmpty:SetPoint("TOP", sf, "TOP", 0, -40); f.upEmpty:SetWidth(PANEL_W)
    f.upEmpty:SetText("|cff9a9aa8이 기간에 잡힌 일정이 없어요|r"); f.upEmpty:Hide()

    -- 선택한 날: 높이가 다른 카드를 차례로 쌓되, 메모 칸 위까지만. 보여 준 개수를 돌려줌
    function f.RenderDay(list, selKey2)
        local y, shown = LIST_Y, 0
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

-- 선택한 일정의 메모: 위 = 달력 메모(일정 설명), 아래 = 내 개인 메모
local pm = {}
f.panelMemo = pm
local MEMO_Y = -366
pm.descLabel = FS(ui, 13, "LEFT")
pm.descLabel:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X, MEMO_Y)
pm.descLabel:SetText("|cffffd100달력 메모|r")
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
pm.myLabel:SetText("|cffffd100내 개인 메모|r")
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
pm.save:SetSize(56, 22); pm.save:SetText("저장")
pm.save:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + PANEL_W - 118, MEMO_Y - 98)
pm.save:SetScript("OnClick", function()
    if selKey then SetMemo(selKey, pm.box:GetText(), true) end
end)
pm.del = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
pm.del:SetSize(56, 22); pm.del:SetText("삭제")
pm.del:SetPoint("LEFT", pm.save, "RIGHT", 4, 0)
pm.del:SetScript("OnClick", function()
    if selKey then SetMemo(selKey, "", true) end
end)

local legend = FS(ui, 12, "LEFT")
legend:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", PANEL_X, 58)
legend:SetWidth(PANEL_W); legend:SetWordWrap(true)
legend:SetText("|cffff8000신화|r  |cffa335ee영웅|r  |cff0070dd일반|r  (배경)\n"
    .. Paint("수락", "accept") .. "  " .. Paint("미정", "tentative") .. "  " .. Paint("거절", "decline") .. "  (제목)")

local footer = FS(ui, 11, "LEFT", "")
footer:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", PANEL_X, 20)
footer:SetWidth(PANEL_W); footer:SetTextColor(0.7, 0.7, 0.7)

---------------------------------------------------------------------
-- 그리기
---------------------------------------------------------------------
function Refresh()
    if not DB then return end
    if not viewMonth then GoToday() end

    -- 이미 같은 달이면 SetAbsMonth를 다시 부르지 않음 (이벤트 무한루프 방지)
    local cur = C_Calendar.GetMonthInfo()
    if not cur or cur.month ~= viewMonth or cur.year ~= viewYear then
        C_Calendar.SetAbsMonth(viewMonth, viewYear)
    end
    local info = C_Calendar.GetMonthInfo()
    if not info then return end

    title:SetText(string.format("%d년 %d월", viewYear, viewMonth))
    local t = C_DateAndTime.GetCurrentCalendarTime()
    local offset = info.firstWeekday - 1 -- 1 = 일요일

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
            for j = 1, 2 do
                local s, ev = c.slots[j], list[j]
                if ev then
                    local col = DiffColor(ev) or NEUTRAL
                    s.bg:SetColorTexture(col[1] * 0.55, col[2] * 0.55, col[3] * 0.55, 0.55) -- 글자가 묻히지 않게 어둡게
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
            c.more:SetText(#list > 2 and ("+" .. (#list - 2)) or "")
        end
    end

    -- 패널: '선택한 날' 이면 그 날짜, '다가오는 일정' 이면 앞으로 30일
    local upcoming = (f.panelMode == "up")
    local list = {}
    local selEv
    if upcoming then
        -- 이미 시작한 지 4시간이 넘은 일정은 빼고 보여줌
        local cutoff = time() - 4 * 3600
        for _, ev in ipairs((f.Upcoming and f.Upcoming(30)) or {}) do
            if not ev.ts or ev.ts >= cutoff then list[#list + 1] = ev end
        end
        selKey = nil
        panelTitle:SetText("다가오는 일정")
    elseif selDay then
        list = GetDay(viewYear, viewMonth, selDay)
        local keep
        for _, ev in ipairs(list) do if ev.key == selKey then keep = true end end
        if not keep then selKey = list[1] and list[1].key or nil end
        panelTitle:SetText(string.format("%d월 %d일", viewMonth, selDay))
    else
        selKey = nil
        panelTitle:SetText("")
    end
    f.tabs.day:SetActive(not upcoming)
    f.tabs.up:SetActive(upcoming, (upcoming and #list > 0) and ("  |cffffd100" .. #list .. "|r") or nil)

    -- 메모 칸은 '선택한 날' 에서만
    for _, w in ipairs({ pm.descLabel, pm.descSF, pm.myLabel, pm.boxBg, pm.save, pm.del }) do
        if w then w:SetShown(not upcoming) end
    end

    f.upSF:SetShown(upcoming)
    if upcoming then
        for _, r in ipairs(f.dayRows) do r.ev = nil; r:Hide() end
        f.RenderUpcoming(list)
    else
        f.upMore:Hide(); f.upEmpty:Hide()
        local shown = f.RenderDay(list, selKey)
        for j = 1, shown do if list[j].key == selKey then selEv = list[j] end end
        if #list > shown then
            panelTitle:SetText(string.format("%d월 %d일  |cffff9f1a+%d|r", viewMonth, selDay, #list - shown))
        end
    end

    -- 선택한 일정의 메모 (위: 달력 메모, 아래: 내 개인 메모)
    if selEv then
        local meta = DB.info[selEv.key]
        local desc = meta and meta.desc
        pm.desc:SetText((desc and desc ~= "") and desc or "|cff777777(작성된 메모가 없거나 아직 저장되지 않았어요. 일정을 한 번 열어 보면 저장돼요)|r")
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
    footer:SetText(string.format("동기화된 캐릭터 %d명\n로그 데이터: %s", n,
        (g and g > 0) and date("%m/%d %H:%M", g) or "없음"))
end

---------------------------------------------------------------------
-- 일정 부가정보 / 참가자 명단 저장
---------------------------------------------------------------------
local queue, queued, tries = {}, {}, {}
local busy -- 지금 백그라운드로 열고 있는 큐 항목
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

-- 열려 있는 일정의 참가자(이름, 직업, 상태)를 저장 → Warcraft Logs 스크립트가 읽어 감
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
    local future = string.sub(key, 1, 10) >= date("%Y-%m-%d")
    local m0 = DB.info[key]
    local needInfo = not m0 or (m0.v or 1) < 2
    local r = DB.roster[key]
    local needRoster = future and (not r or time() - r.updated > 6 * 3600)
    if not (needInfo or needRoster) then return end
    queued[key] = true
    queue[#queue + 1] = { offset = offset, day = day, index = index, key = key }
end

---------------------------------------------------------------------
-- 일정 상세 창 (왼쪽: 일정 정보/메모/요약/버튼, 오른쪽: 참가자 전원)
---------------------------------------------------------------------
local PRIORITY = { [1] = 1, [3] = 1, [6] = 1, [8] = 2, [5] = 3, [0] = 4, [7] = 4, [2] = 5, [4] = 5 }
local ROW_H = 20
local D_W = 800
local LEFT_W = 380
local RX = 408                -- 오른쪽(참가자) 열 시작 x
local R_W = D_W - RX - 16
local ROW_W = R_W - 28        -- 스크롤바 자리를 뺀 행 너비

local d = CreateFrame("Frame", "WarbandCalendarDetail", f, "BasicFrameTemplateWithInset")
d:SetSize(D_W, 700)
d:SetPoint("TOPLEFT", f, "TOPRIGHT", 4, 0)
d:SetClampedToScreen(true)
d:Hide()
if d.SetTitle then d:SetTitle("일정 보기") elseif d.TitleText then d.TitleText:SetText("일정 보기") end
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

local currentEv   -- 지금 열려 있는 일정의 GetDayEvent 정보
local currentLive -- { day, index } 실시간 달력에서의 위치
local canEdit = false

local function Label(text, x, y, size)
    local fs = FS(dui, size or 13, "LEFT")
    fs:SetPoint("TOPLEFT", x, y)
    fs:SetText(text)
    return fs
end

-- 왼쪽 열: 일정 정보
d.name = FS(dui, 22, "LEFT");    d.name:SetPoint("TOPLEFT", 16, -36);   d.name:SetWidth(LEFT_W)
d.when = FS(dui, 14, "LEFT");    d.when:SetPoint("TOPLEFT", 16, -66)
d.kind = FS(dui, 14, "LEFT");    d.kind:SetPoint("TOPLEFT", 16, -86);   d.kind:SetWidth(LEFT_W)
d.creator = FS(dui, 12, "LEFT"); d.creator:SetPoint("TOPLEFT", 16, -106); d.creator:SetTextColor(0.75, 0.75, 0.75)
d.lockBadge = FS(dui, 13, "RIGHT"); d.lockBadge:SetPoint("TOPLEFT", 150, -105); d.lockBadge:SetWidth(LEFT_W - 134)
d.warnBadge = FS(dui, 13, "RIGHT"); d.warnBadge:SetPoint("TOPLEFT", 120, -65); d.warnBadge:SetWidth(LEFT_W - 104)
d.warnBadge:SetWordWrap(false)

-- 초청 메모(일정 설명): 길면 스크롤
Label("|cffffd100달력 메모|r", 16, -128)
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

-- 내 개인 메모 (일정별로 저장, 나만 볼 수 있음)
Label("|cffffd100내 개인 메모|r", 16, -234)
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

-- 같은 일정의 메모는 상세 창/오른쪽 패널 어디서 저장해도 서로 맞춰짐
function SetMemo(key, text, announce)
    if not DB or not key then return end
    text = string.gsub(text or "", "^%s*(.-)%s*$", "%1")
    DB.memos[key] = (text ~= "") and text or nil
    if d.memoKey == key then d.memoBox:SetText(text) end
    if pm.memoKey == key then pm.box:SetText(text) end
    d.memoBox:ClearFocus(); pm.box:ClearFocus()
    if announce then Say(text ~= "" and "메모를 저장했어요." or "메모를 삭제했어요.") end
    if f:IsShown() then Refresh() end
end

local function SaveMemo(clear)
    SetMemo(d.curKey, clear and "" or (d.memoBox:GetText() or ""), true)
end

d.memoSave = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.memoSave:SetSize(56, 22); d.memoSave:SetText("저장")
d.memoSave:SetPoint("TOPLEFT", d, "TOPLEFT", LEFT_W - 118, -230)
d.memoSave:SetScript("OnClick", function() SaveMemo(false) end)
d.memoDel = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.memoDel:SetSize(56, 22); d.memoDel:SetText("삭제")
d.memoDel:SetPoint("LEFT", d.memoSave, "RIGHT", 4, 0)
d.memoDel:SetScript("OnClick", function() SaveMemo(true) end)

-- 요약
d.sumStatus = FS(dui, 14, "LEFT"); d.sumStatus:SetPoint("TOPLEFT", 16, -330); d.sumStatus:SetWidth(LEFT_W)
d.sumTarget = FS(dui, 14, "LEFT"); d.sumTarget:SetPoint("TOPLEFT", 16, -352); d.sumTarget:SetWidth(LEFT_W)
d.sumLog = FS(dui, 14, "LEFT");    d.sumLog:SetPoint("TOPLEFT", 16, -374);    d.sumLog:SetWidth(LEFT_W)
d.sumRole = FS(dui, 14, "LEFT");   d.sumRole:SetPoint("TOPLEFT", 16, -396);   d.sumRole:SetWidth(LEFT_W)
d.sumClass = FS(dui, 14, "LEFT");  d.sumClass:SetPoint("TOPLEFT", 16, -418)
d.sumClass:SetSize(LEFT_W, 48); d.sumClass:SetJustifyV("TOP"); d.sumClass:SetWordWrap(true)

d.sumMissing = FS(dui, 14, "LEFT"); d.sumMissing:SetPoint("TOPLEFT", 16, -470)
d.sumMissing:SetSize(LEFT_W, 44); d.sumMissing:SetJustifyV("TOP"); d.sumMissing:SetWordWrap(true)
d.note = FS(dui, 12, "LEFT"); d.note:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 16, 18)
d.note:SetSize(LEFT_W, 64); d.note:SetJustifyV("BOTTOM"); d.note:SetWordWrap(true)

-- 오른쪽 열 맨 위: 로그 점수를 어느 레이드/난이도 기준으로 보고 있는지 + 불일치 경고
d.logBase = FS(dui, 13, "LEFT")
d.logBase:SetPoint("TOPLEFT", RX + 6, -40)
d.logBase:SetSize(R_W - 124, 34); d.logBase:SetJustifyV("TOP"); d.logBase:SetWordWrap(true)
if d.logBase.SetMaxLines then d.logBase:SetMaxLines(2) end -- 경고가 길어도 아래 머리글과 겹치지 않게
d.logBtn = CreateFrame("Button", nil, d, "UIPanelButtonTemplate")
d.logBtn:SetSize(112, 22); d.logBtn:SetText("기준 지정")
d.logBtn:SetPoint("TOPLEFT", d, "TOPLEFT", RX + R_W - 112, -38)
RegFont(d.logBtn:GetFontString(), 12, "")

-- 오른쪽 열: 참가자 전원 (닉네임 | 평균 로그 | 상태)
Label("|cffffd100닉네임|r", RX + 6, -80)
local hdr2 = FS(dui, 13, "CENTER"); hdr2:SetPoint("TOPLEFT", RX + 198, -80); hdr2:SetWidth(70); hdr2:SetText("|cffffd100평균 로그|r")
local hdr3 = FS(dui, 13, "RIGHT");  hdr3:SetPoint("TOPLEFT", RX + 262, -80); hdr3:SetWidth(80); hdr3:SetText("|cffffd100상태|r")

local sf = CreateFrame("ScrollFrame", nil, d, "UIPanelScrollFrameTemplate")
sf:SetPoint("TOPLEFT", d, "TOPLEFT", RX, -100)
sf:SetPoint("BOTTOMRIGHT", d, "BOTTOMRIGHT", -34, 16)
d.content = CreateFrame("Frame", nil, sf)
d.content:SetSize(ROW_W, 10)
sf:SetScrollChild(d.content)
d.rows = {}

-- 호출 가능한 달력 API 래퍼 (없거나 오류면 채팅창에 알려줌)
local function Cal(fname, ...)
    local fn = C_Calendar[fname]
    if not fn then Say("이 클라이언트에서는 지원하지 않는 기능이에요: " .. fname); return false end
    local ok, err = pcall(fn, ...)
    if not ok then Say("오류: " .. tostring(err)); return false end
    return true
end

-- 달력 작업은 한 번에 하나씩만 처리돼요 → 이전 작업이 끝날 때까지 기다렸다가 다음 작업을 실행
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
-- steps = { { fn = function, invite = true/false, delay = 초 }, ... }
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

-- 관리자용 행 메뉴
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
        { text = Paint("확정 (수락 처리)", "accept"), fn = function() Cal("EventSetInviteStatus", inv.idx, 3); RenderSoon() end },
        { text = Paint("대기", "tentative"),          fn = function() Cal("EventSetInviteStatus", inv.idx, 5); RenderSoon() end },
        { text = Paint("불참 (거절 처리)", "decline"), fn = function() Cal("EventSetInviteStatus", inv.idx, 4); RenderSoon() end },
    }
    if inv.mod ~= "CREATOR" then
        if inv.mod == "MODERATOR" then
            items[#items + 1] = { text = "관리자 해제", fn = function() Cal("EventClearModerator", inv.idx); RenderSoon() end }
        else
            items[#items + 1] = { text = "관리자 지정", fn = function() Cal("EventSetModerator", inv.idx); RenderSoon() end }
        end
        items[#items + 1] = { text = "|cfff07272초대 취소|r", fn = function() Cal("EventRemoveInvite", inv.idx); RenderSoon() end }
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

-- 상세 창 채우기. data: { key, title, t, meta, desc, creator, list, canEdit, live, locked, ctype, savedAt, chars }
local function FillDetail(data)
    local t, meta = data.t, data.meta
    d.curKey = data.key
    d.stored = not data.live

    local idx, manual = LG.Diff(data.key, meta, data.title)
    local diff = idx and DIFFICULTY[idx]
    local nameText = data.title or ""
    d.name:SetText(diff and string.format("|cff%02x%02x%02x%s|r", Byte(diff.color[1]), Byte(diff.color[2]), Byte(diff.color[3]), nameText) or nameText)
    d.when:SetText(t and string.format("%d년 %d월 %d일 %02d:%02d", t.year, t.month, t.monthDay, t.hour, t.minute) or "")
    if meta and meta.label then
        d.kind:SetText((TYPE_NAMES[meta.etype] or "") .. " - " .. meta.label)
    else
        d.kind:SetText("")
    end
    d.creator:SetText(data.creator and ("만든 캐릭터: " .. data.creator) or "")
    d.lockBadge:SetText(data.locked and "|cffffd100[잠김]|r |cffdddddd응답을 바꿀 수 없어요|r" or "")
    d.warnBadge:SetText(data.overlapText or "")

    -- 초청 메모(일정 설명)
    local desc = data.desc
    if not desc or desc == "" then
        d.desc:SetText("|cff777777(작성된 메모가 없어요)|r")
    else
        d.desc:SetText(desc)
    end
    descChild:SetHeight(math.max((d.desc:GetStringHeight() or 0) + 8, 80))

    -- 내 개인 메모: 같은 일정을 보는 동안 입력 중인 글을 덮어쓰지 않음
    if d.memoKey ~= data.key then
        d.memoKey = data.key
        d.memoBox:SetText(data.key and DB.memos[data.key] or "")
    end

    canEdit = data.live and data.canEdit and true or false
    local list = data.list
    table.sort(list, function(a, b)
        local pa, pb = PRIORITY[a.status] or 9, PRIORITY[b.status] or 9
        if pa ~= pb then return pa < pb end
        return a.name < b.name
    end)

    d.curList, d.curMeta, d.curTitle = list, meta, data.title
    -- 집계: 응답별 인원, 직업별 인원(수락), 로그 평균/역할별 평균
    local cnt = { accept = 0, decline = 0, tentative = 0, pending = 0 }
    local classCount = {}
    local S = Scores()
    local wd = diff and diff.wcl
    -- 점수를 어느 레이드 기준으로 볼지: 수동 지정이 있으면 그것, 없으면 일정의 장소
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

    d.sumStatus:SetText(string.format("%s %d  %s %d  %s %d  |cffc9cdd8응답없음 %d|r  (총 %d명)",
        Paint("수락", "accept"), cnt.accept, Paint("미정", "tentative"), cnt.tentative,
        Paint("거절", "decline"), cnt.decline, cnt.pending, #list))

    -- 목표 인원: 신화 20명, 영웅/일반 30명
    local target = diff and diff.size
    if target then
        local short = target - cnt.accept
        local tail
        if short > 0 then tail = "|cfff07272부족 " .. short .. "명|r"
        elseif short < 0 then tail = "|cffff9f1a초과 " .. (-short) .. "명|r"
        else tail = "|cff6fdc8c인원 충족|r" end
        d.sumTarget:SetText(string.format("목표 %d명 (%s)  수락 %d명  %s", target, diff.name, cnt.accept, tail))
    else
        d.sumTarget:SetText("")
    end

    if not S then
        d.sumLog:SetText("|cff999999로그 데이터 없음 (WarbandCalendarData.lua)|r")
    elseif not wd then
        d.sumLog:SetText("|cff999999난이도를 알 수 없어 로그 평균을 계산할 수 없어요|r")
    else
        d.sumLog:SetText(string.format("%s 평균 %s  ·  로그 %d/%d명", diff.name, logN > 0 and ParseText(logSum / logN) or "|cff777777-|r", logN, cnt.accept))
    end

    -- 로그 점수의 기준(레이드 + 난이도)과, 공대장이 다르게 적었을 때의 경고
    do
        local base = (ov and ov.label) or (meta and meta.label)
        local shown = zoneName or LG.RaidBase(base)
        if shown == "" then shown = nil end
        local txt
        if not S then
            txt = "|cff999999로그 기준: 점수 데이터를 먼저 받아 오세요|r"
        else
            txt = "로그 기준: " .. (shown or "|cff999999레이드 모름|r")
                .. (diff and ("  " .. string.format("|cff%02x%02x%02x%s|r",
                    Byte(diff.color[1]), Byte(diff.color[2]), Byte(diff.color[3]), diff.name)) or "")
                .. (manual and "  |cffffd100(수동 지정)|r" or "")
        end
        local warns = {}
        local da, db = LG.DiffConflict(meta, data.title)
        if da and db and not manual then
            warns[#warns + 1] = string.format("난이도가 달라요 · 장소 %s / 제목 %s", DIFFICULTY[da].name, DIFFICULTY[db].name)
        end
        local ra, rb = LG.RaidConflict(meta, data.title)
        if ra and rb and not manual then
            warns[#warns + 1] = string.format("레이드가 달라요 · 장소 %s / 제목 %s", ra, rb)
        end
        if mixed and not zoneId then
            warns[#warns + 1] = string.format("이 레이드 점수가 없어 %s 점수로 보여 줘요", mixed)
        elseif mixed then
            warns[#warns + 1] = string.format("일부 %s 점수", mixed)
        end
        if #warns > 0 then txt = txt .. "\n|cffff9f1a! " .. table.concat(warns, " / ") .. "|r" end
        d.logBase:SetText(txt)
        d.logBtn:Show()
        d.logBtn:SetText(manual and "기준 고치기" or "기준 지정")
    end

    local rp = {}
    for _, code in ipairs({ "T", "H", "D" }) do
        local r = roles[code]
        if r[1] > 0 then rp[#rp + 1] = string.format("%s %d명 %s", RoleText(code), r[1], ParseText(r[2] / r[1])) end
    end
    d.sumRole:SetText(#rp > 0 and table.concat(rp, "   ") or "|cff777777역할별 평균: 로그 데이터 필요|r")

    local function LocalClass(c) return (LOCALIZED_CLASS_NAMES_MALE and LOCALIZED_CLASS_NAMES_MALE[c]) or c end
    local cc = {}
    for class, n in pairs(classCount) do cc[#cc + 1] = { class = class, n = n } end
    table.sort(cc, function(a, b) if a.n ~= b.n then return a.n > b.n end return a.class < b.class end)
    local parts = {}
    for _, c in ipairs(cc) do parts[#parts + 1] = ColoredName(LocalClass(c.class), c.class) .. " " .. c.n end
    d.sumClass:SetText(#parts > 0 and ("직업(수락): " .. table.concat(parts, "  ")) or "")

    -- 직업별로 최소 1명은 있어야 함 → 없는 직업 표시
    if diff then
        local missing = {}
        for _, c in ipairs(ALL_CLASSES) do
            if not classCount[c] then missing[#missing + 1] = ColoredName(LocalClass(c), c) end
        end
        if #missing > 0 then
            d.sumMissing:SetText("|cfff07272필요 직업 (" .. #missing .. "):|r " .. table.concat(missing, ", "))
        else
            d.sumMissing:SetText("|cff6fdc8c모든 직업이 1명 이상이에요|r")
        end
    else
        d.sumMissing:SetText("")
    end

    -- 참가자 행 (전원 표시, 넘치면 스크롤)
    d.content:SetHeight(math.max(#list * ROW_H, 1))
    for i = 1, math.max(#list, #d.rows) do
        local p = list[i]
        if p then
            local row = GetRow(i)
            local sc = S and S[p.full]
            local e = p.score
            local k = Kind(p.status)
            local tag = sc and ROLE_NAMES[sc.r]
            row.inv = p
            row.name:SetText((tag and ("|cff" .. ROLE_HEX[sc.r] .. "[" .. tag .. "]|r ") or "") .. ColoredName(ShortName(p.name), p.class)
                .. ((p.mod == "MODERATOR" or p.mod == "CREATOR") and " |cffffd100★|r" or ""))
            -- 다른 레이드 점수로 대신 보여 주는 사람은 * 로 구분
            row.score:SetText(ParseText(e and e.b) .. ((e and p.other) and "|cffff9f1a*|r" or ""))
            row.status:SetText(Paint(STATUS[p.status] or "?", k))
            row:Show()
        elseif d.rows[i] then
            d.rows[i].inv = nil; d.rows[i]:Hide()
        end
    end

    -- 창 높이: 참가자 전원이 보이도록 키우고, 화면을 넘으면 스크롤
    local need = 100 + #list * ROW_H + 24
    d:SetHeight(math.max(684, math.min(need, MaxDetailHeight())))

    -- 응답/관리 버튼은 지금 접속한 캐릭터의 실시간 일정일 때만
    d.accept:SetShown(data.live)
    d.decline:SetShown(data.live)
    d.tent:SetShown(data.live and data.ctype == "PLAYER")
    for _, w in ipairs(d.mgr) do w:SetShown(canEdit) end
    if d.presetSave then
        d.presetSave:SetShown(#list > 0)
        d.presetInv:SetShown(canEdit and data.live and true or false)
    end
    d.lock:SetText(data.locked and "잠금 해제" or "잠금")

    if data.live then
        d.note:SetText("")
    else
        local lines = { "|cffff9f1a저장된 정보예요.|r 응답/관리는 해당 캐릭터로 접속해야 해요:" }
        local chars = {}
        for _, c in ipairs(data.chars or {}) do chars[#chars + 1] = c end
        table.sort(chars, function(x, y) return (x.name or "") < (y.name or "") end)
        for _, c in ipairs(chars) do
            lines[#lines + 1] = "    ●  " .. ColoredName(c.name, c.class) .. "   " .. Paint(STATUS[c.status] or "?", Kind(c.status))
        end
        if data.savedAt then lines[#lines + 1] = "|cff999999마지막 동기화 " .. date("%m/%d %H:%M", data.savedAt) .. "|r" end
        SetFS(d.note, 13, "OUTLINE")
        d.note:SetHeight(#lines * 18 + 6)
        d.note:SetText(table.concat(lines, "\n"))
        local needH = 530 + #lines * 18 + 34 -- 캐릭터가 많아도 전부 보이도록 창을 키움
        if needH > d:GetHeight() then d:SetHeight(needH) end
    end
end

-- 지금 접속한 캐릭터의 실시간 일정으로 채우기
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

-- 다른 캐릭터의 일정: 그 캐릭터로 접속했을 때 저장해 둔 정보로 채우기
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
-- 응답 (수락/미정/거절) + 관리 기능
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
    if not currentEv then Say("먼저 일정을 열어 주세요."); return end
    -- 기본 달력 UI를 (화면에 띄우지 않고) 미리 불러 둠: 달력 API가 이게 있어야 반응하는 경우가 있음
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

    ApplyMyStatus(currentEv, newStatus) -- 서버 응답 전에도 화면에 바로 반영
    if f:IsShown() then Refresh() end
    local live = currentLive
    C_Timer.After(0.7, function()
        if d:IsShown() and not d.stored then RenderDetail() end
    end)
    C_Timer.After(2.0, function()
        local cur = live and C_Calendar.GetDayEvent(0, live.day, live.index)
        if cur and cur.inviteStatus ~= newStatus then
            Say("응답이 서버에 아직 반영되지 않은 것 같아요. 인게임 달력에서 상태를 확인해 주세요.")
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

d.accept = MakeBtn(Paint("수락", "accept"), 16, 116, function() Respond("accept") end)
d.tent = MakeBtn(Paint("미정", "tentative"), 140, 116, function() Respond("tentative") end)
d.decline = MakeBtn(Paint("거절", "decline"), 264, 116, function() Respond("decline") end)

-- 관리 줄: 이름으로 초대 / 잠금 / 삭제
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

d.invite = MakeBtn("초대", 132, 56, DoInvite, 52); d.mgr[#d.mgr + 1] = d.invite
d.lock = MakeBtn("잠금", 192, 80, function() d.ToggleLock() end, 52); d.mgr[#d.mgr + 1] = d.lock
d.delete = MakeBtn("|cfff07272일정 삭제|r", 276, 104, function()
    StaticPopup_Show("WARBANDCAL_DELETE", (currentEv and currentEv.title) or "")
end, 52); d.mgr[#d.mgr + 1] = d.delete

d.edit = MakeBtn("일정 수정", 16, 96, function() d.OpenEditor("edit") end, 88)
d.mgr[#d.mgr + 1] = d.edit
local wlabel = FS(dui, 13, "LEFT")
wlabel:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 124, 97); wlabel:SetText("매주 복사:")
d.mgr[#d.mgr + 1] = wlabel
d.weeks = CreateFrame("EditBox", nil, d, "InputBoxTemplate")
d.weeks:SetSize(34, 24); d.weeks:SetAutoFocus(false); d.weeks:SetNumeric(true); d.weeks:SetMaxLetters(2)
d.weeks:SetText("4"); d.weeks:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 200, 91)
RegFont(d.weeks, 13, "")
d.mgr[#d.mgr + 1] = d.weeks
local wlabel2 = FS(dui, 13, "LEFT")
wlabel2:SetPoint("BOTTOMLEFT", d, "BOTTOMLEFT", 238, 97); wlabel2:SetText("주")
d.mgr[#d.mgr + 1] = wlabel2
d.copy = MakeBtn("주간 복사", 262, 100, function() d.AskCopy() end, 88)
d.mgr[#d.mgr + 1] = d.copy

StaticPopupDialogs["WARBANDCAL_DELETE"] = {
    text = "이 일정을 삭제할까요?\n%s",
    button1 = "삭제", button2 = "취소",
    OnAccept = function()
        d.DeleteCurrent()
    end,
    timeout = 0, whileDead = true, hideOnEscape = true,
}

for _, w in ipairs(d.mgr) do w:Hide() end

function OpenDetail(ev)
    if not selDay then return end
    busy, queue, queued = nil, {}, {} -- 사용자가 직접 열 때는 백그라운드 보강 중단
    menu:Hide(); catcher:Hide()
    -- 지금 접속한 캐릭터의 실시간 달력에서 같은 일정을 찾음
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
    -- 지금 캐릭터에게는 없는 일정 → 다른 캐릭터로 접속했을 때 저장해 둔 정보를 보여줌
    currentEv, currentLive = nil, nil
    RenderStored(ev)
    d:Show()
end

---------------------------------------------------------------------
-- 백그라운드 보강: 모르는 공격대/던전 일정을 하나씩 열어 난이도와 참가자를 읽음
---------------------------------------------------------------------
local function NextSoon() C_Timer.After(0.4, ProcessQueue) end

function ProcessQueue()
    if busy or not DB or d:IsShown() then return end
    local item = table.remove(queue, 1)
    if not item then return end
    queued[item.key] = nil
    tries[item.key] = (tries[item.key] or 0) + 1

    -- 그 사이 달을 넘겼거나 목록이 바뀌었으면 건너뜀
    local mi = C_Calendar.GetMonthInfo(item.offset)
    local ev = mi and C_Calendar.GetDayEvent(item.offset, item.day, item.index)
    if not ev or not ev.startTime
        or EventKey(DateKey(mi.year, mi.month, item.day), ev.startTime.hour, ev.startTime.minute, ev.title or "", ev.eventID) ~= item.key then
        return ProcessQueue()
    end

    busy = item
    C_Calendar.OpenEvent(item.offset, item.day, item.index)
    C_Timer.After(4, function()
        if busy == item then busy = nil; ProcessQueue() end -- 응답이 없으면 다음으로
    end)
end

local function FinishEnrich()
    local item = busy
    CacheEventInfo(C_Calendar.GetEventInfo(), item.key)
    -- 참가자 목록은 일정이 열린 뒤 조금 있다가 도착하므로 잠깐 기다렸다가 읽음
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
-- 미니맵 버튼 (드래그로 위치 이동, 왼쪽 클릭: 열기/닫기, 오른쪽 클릭: 새로고침)
---------------------------------------------------------------------
local atan2 = math.atan2 or function(y, x) return math.atan(y, x) end
local mm = CreateFrame("Button", "WarbandCalendarMinimapButton", Minimap)
mm:SetSize(32, 32)
mm:SetFrameStrata("MEDIUM"); mm:SetFrameLevel(8)
mm:RegisterForClicks("LeftButtonUp", "RightButtonUp")
mm:RegisterForDrag("LeftButton")
mm.cal = MakeCalIcon(mm, 22)
mm.cal:SetPoint("CENTER", 0, 1)
local function UpdateMinimapDay() -- 오늘 날짜(서버 기준)를 아이콘에 표시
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
    GameTooltip:AddLine("Warband Calendar")
    GameTooltip:AddLine("왼쪽 클릭: 달력 열기/닫기", 1, 1, 1)
    GameTooltip:AddLine("오른쪽 클릭: 새로고침", 1, 1, 1)
    GameTooltip:AddLine("Shift+오른쪽 클릭: 설정", 1, 1, 1)
    GameTooltip:AddLine("드래그: 위치 이동", 1, 1, 1)
    GameTooltip:Show()
end)
mm:SetScript("OnLeave", function() GameTooltip:Hide() end)

---------------------------------------------------------------------
-- 일정 만들기 / 수정 / 삭제 / 초대 / 매주 복사
--  · 새 일정: 달력 오른쪽 위 '새 일정' 버튼, 날짜 칸 더블클릭, /wcal new
--  · 만들기·수정이 끝나면 그 일정의 세부 창으로 자동 이동
--  ※ 달력 작업은 한 번에 하나씩만 처리되어서, 여러 개를 할 때는 끝날 때까지 기다리며 차례로 보내요.
---------------------------------------------------------------------
local function BuildEditor()
    local EVTYPES = { [0] = "공격대", [1] = "던전", [2] = "PvP", [3] = "모임", [4] = "기타" }
    local DIFF_FILTERS = {
        { name = "전체", ids = nil },
        { name = "신화", ids = { [16] = true, [23] = true, [8] = true } },
        { name = "영웅", ids = { [15] = true, [2] = true } },
        { name = "일반", ids = { [14] = true, [1] = true } },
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
    if E.SetTitle then E:SetTitle("일정 만들기 / 수정") elseif E.TitleText then E.TitleText:SetText("일정 만들기 / 수정") end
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

    Label("제목", 24, -44)
    local titleEB = Edit(24, -64, 490, false, 60)
    Label("날짜 (년 / 월 / 일)", 24, -104)
    local yEB, moEB, dEB = Edit(24, -124, 64, true, 4), Edit(100, -124, 40, true, 2), Edit(152, -124, 40, true, 2)
    Label("시간 (24시간제, 시 : 분)", 290, -104)
    local hEB, miEB = Edit(290, -124, 40, true, 2), Edit(342, -124, 40, true, 2)

    -- 종류: 한눈에 보이는 선택 버튼
    Label("종류", 24, -166)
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

    -- 공격대/던전: 난이도 필터 + 현재 확장팩 보기 + 목록에서 고르기
    local listLabel = Label("공격대 / 던전 (목록에서 눌러 고르세요)", 24, -226)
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
    emptyFS:SetText("|cff999999(조건에 맞는 장소가 없어요. 난이도 필터나 '현재 확장팩만 보기'를 바꿔 보세요)|r")

    -- 공격대 찾기(LFR) 항목은 일정 만들기에 쓰지 않으므로 목록에서 뺌
    local function IsLfr(t) return t.isLfr or t.difficultyId == 17 or t.difficultyId == 7 or t.difficultyId == 151 end

    -- '난이도 + 공격대 이름' 으로 표시 (난이도는 등급 색). 이름에 이미 '(신화)' 가 있으면 중복되지 않게 뺌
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
        -- 최신 확장팩 → 공격대 이름 → 신화·영웅·일반 순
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
        expBtn:SetText(expOnly and "현재 확장팩만 보기: 켬" or "현재 확장팩만 보기: 끔")
        if raidLike then
            local items = FilteredItems()
            lb:SetItems(items, texSel)
            emptyFS:SetShown(#items == 0)
        else
            emptyFS:Hide()
        end
    end

    Label("설명 (초청 메모)", 24, -428)
    local dbox = CreateFrame("Frame", nil, E)
    dbox:SetPoint("TOPLEFT", E, "TOPLEFT", 24, -448); dbox:SetSize(510, 84)
    local dt = dbox:CreateTexture(nil, "BACKGROUND")
    dt:SetAllPoints(); dt:SetColorTexture(1, 1, 1, 0.08)
    local descEB = CreateFrame("EditBox", nil, dbox)
    descEB:SetMultiLine(true); descEB:SetAutoFocus(false); descEB:SetMaxLetters(255)
    descEB:SetFont(FONT, 13, ""); RegFont(descEB, 13, "")
    descEB:SetPoint("TOPLEFT", dbox, "TOPLEFT", 6, -6); descEB:SetPoint("BOTTOMRIGHT", dbox, "BOTTOMRIGHT", -6, 6)
    descEB:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

    local inviteLabel = Label("초대할 캐릭터 (쉼표로 구분 · 새 일정을 만든 직후 자동으로 초대해요)", 24, -540)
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

    -- 서버에 반영된 뒤 달력을 다시 읽음
    local function Reload()
        for _, wait in ipairs({ 1.0, 3.0 }) do
            C_Timer.After(wait, function()
                C_Calendar.OpenCalendar()
                pcall(Snapshot)
                if f:IsShown() then Refresh() end
            end)
        end
    end

    -- 해당 일정의 세부 창으로 자동 이동 (달력 데이터가 올 때까지 잠시 기다리며 다시 시도)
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
                -- 새로 만든 일정은 ID를 모르므로 제목·시간이 같은 것 중 가장 새 일정을 찾음
                if ev.base == base and (not found or (ev.id or 0) > (found.id or 0)) then found = ev end
            end
            if found then
                OpenDetail(found)
                if onOpen then C_Timer.After(0.8, onOpen) end
            elseif tries < 10 then
                C_Timer.After(1.0, attempt)
            else
                Say("바뀐 일정을 달력에서 찾지 못했어요. 달력을 새로고침(미니맵 버튼 오른쪽 클릭)해 보세요.")
            end
        end
        C_Timer.After(1.2, attempt)
    end
    d.GotoEvent = GotoEvent

    -- 사람 초대: 한 명씩 차례로 (달력이 이전 작업을 끝낼 때까지 기다림)
    function d.InviteNames(names)
        if #names == 0 then return end
        if not d:IsShown() or d.stored or not currentEv then
            Say("초대하려면 그 일정의 세부 창을 열어 둔 상태여야 해요.")
            return
        end
        if Calendar_LoadUI and not CalendarFrame then pcall(Calendar_LoadUI) end
        local steps = {}
        for _, nm in ipairs(names) do
            steps[#steps + 1] = { invite = true, delay = 0.8, fn = function() Cal("EventInvite", nm) end }
        end
        Say(#names .. "명을 차례로 초대해요...")
        CalQ.Run(steps, function()
            Say("초대를 모두 보냈어요. (이미 초대된 사람은 무시돼요)")
            C_Timer.After(0.8, function() if d:IsShown() and not d.stored then RenderDetail() end end)
        end)
    end

    local confirmedOverlap = false
    local function Save()
        local title = Trim(titleEB:GetText())
        if title == "" then Say("제목을 입력해 주세요."); return end
        local y, m, dd = tonumber(yEB:GetText()), tonumber(moEB:GetText()), tonumber(dEB:GetText())
        local h, mi = tonumber(hEB:GetText()), tonumber(miEB:GetText())
        if not (y and m and dd and h and mi) or m < 1 or m > 12 or dd < 1 or dd > DaysIn(y, m)
            or h < 0 or h > 23 or mi < 0 or mi > 59 then
            Say("날짜와 시간을 확인해 주세요. (월 1~12, 일은 그 달의 일수, 시 0~23, 분 0~59)")
            return
        end
        if (etype == 0 or etype == 1) and #texAll > 0 and not texSel then
            Say("공격대/던전 목록에서 장소(난이도)를 눌러 골라 주세요.")
            return
        end
        if mode == "edit" and (not d:IsShown() or d.stored) then
            Say("수정하려면 일정 세부 창을 열어 둔 상태여야 해요.")
            return
        end
        -- 같은 날짜·시간에 이미 다른 일정이 있으면 먼저 물어봄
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
            if d:IsShown() then d:Hide() end -- 열려 있던 일정과 헷갈리지 않게 닫기
            ok = Cal("CreatePlayerEvent")
        end
        ok = ok and Cal("EventSetTitle", title) and Cal("EventSetDescription", descEB:GetText() or "")
            and Cal("EventSetDate", m, dd, y) and Cal("EventSetTime", h, mi) and Cal("EventSetType", etype)
        if ok and texSel then ok = Cal("EventSetTextureID", texSel) end
        if ok then
            if mode == "new" then ok = Cal("AddEvent") else ok = Cal("UpdateEvent") end
        end
        if not ok then
            Say("저장하지 못했어요. 와우가 애드온의 일정 저장을 막은 것일 수 있어요. '기본 달력에서 열기'를 사용해 주세요.")
            return
        end
        if oldKey then DB.info[oldKey] = nil end -- 장소/난이도가 바뀌었을 수 있으니 다시 읽게 함
        Say(mode == "new" and "새 일정을 만들었어요. 잠시 뒤 세부 창으로 이동해요." or "일정을 수정했어요. 잠시 뒤 세부 창으로 이동해요.")
        E:Hide()
        Reload()
        local newKey = EventKey(DateKey(y, m, dd), h, mi, title)
        GotoEvent(newKey, (#names > 0) and function() d.InviteNames(names) end or nil)
    end

    StaticPopupDialogs["WARBANDCAL_OVERLAP"] = {
        text = "|cffff9f1a경고|r  %s 에 이미 다른 일정이 있어요:\n%s\n\n그래도 저장할까요?",
        button1 = "저장", button2 = "취소",
        OnAccept = function() confirmedOverlap = true; Save() end,
        timeout = 0, whileDead = true, hideOnEscape = true,
    }
    local saveBtn = Btn("저장", 24, -644, 150, Save)
    Btn("취소", 184, -644, 110, function() E:Hide() end)
    Btn("기본 달력에서 열기", 304, -644, 230, function()
        if ToggleCalendar then pcall(ToggleCalendar) else Say("기본 달력을 열 수 없어요.") end
    end)

    -- 프리셋 불러오기: 초대 명단(+ 설정에 따라 제목·장소·시간·설명)을 한 번에 채움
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
        Say(string.format("프리셋 '%s' 를 불러왔어요. 초대 %d명%s", p.name, #names,
            (t and PR.Opt("tpl")) and " · 제목/장소/시간도 채웠어요" or ""))
    end

    local importBtn
    importBtn = Btn("프리셋 불러오기", 394, -562, 140, function()
        local items = PR.MenuItems(ApplyPreset)
        items[#items + 1] = { text = "|cffffd100프리셋 관리…|r", fn = function() PR.OpenManager() end }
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
                Say("먼저 수정할 일정의 세부 창을 열어 주세요."); return
            end
            titleEB:SetText(info.title or ""); descEB:SetText(info.description or "")
            local t = info.time or {}
            y, m, dd, h, mi = t.year, t.month, t.monthDay, t.hour, t.minute
            etype = info.eventType or 4
            filterIdx, texSel = 1, info.textureIndex
            LoadTextures()
            -- 지금 장소가 '현재 확장팩' 밖이면 필터를 꺼서 목록에 보이게 함
            expOnly = true
            local tex = texSel and texAll[texSel]
            if tex and (tex.expansionLevel or 0) < maxExp then expOnly = false end
            noteFS:SetText("※ 이미 만들어진 일정을 고쳐요. 초대받은 사람들에게도 변경이 반영돼요. 저장하면 이 일정의 세부 창으로 다시 돌아와요.")
        else
            titleEB:SetText(""); descEB:SetText(""); inviteEB:SetText("")
            local now = C_DateAndTime.GetCurrentCalendarTime()
            y, m, dd = viewYear or now.year, viewMonth or now.month, selDay or now.monthDay
            h, mi = 20, 0
            etype, filterIdx, expOnly, texSel = 0, 1, true, nil
            LoadTextures()
            noteFS:SetText("※ 지금 접속한 캐릭터로 새 일정을 만들어요. 과거 시간은 만들 수 없어요. 만든 뒤 자동으로 세부 창이 열리고 초대를 보내요.")
        end
        yEB:SetText(tostring(y or "")); moEB:SetText(tostring(m or "")); dEB:SetText(tostring(dd or ""))
        hEB:SetText(tostring(h or "")); miEB:SetText(tostring(mi or ""))
        E:Show()
        Redraw()
    end

    -- 일정 잠금/해제: 잠금도 '수정'이라서 Set/Clear 뒤에 UpdateEvent(저장)를 해야 서버에 반영돼요
    function d.ToggleLock()
        local ok, info = pcall(C_Calendar.GetEventInfo)
        if not ok or not info or not d:IsShown() or d.stored then Say("잠글 일정의 세부 창을 먼저 열어 주세요."); return end
        local lock = not info.isLocked
        local key = d.curKey
        if lock then ok = Cal("EventSetLocked") else ok = Cal("EventClearLocked") end
        ok = ok and Cal("UpdateEvent")
        if not ok then
            Say("잠금을 바꾸지 못했어요. 와우가 막은 것일 수 있어요. 기본 달력에서 바꿔 주세요.")
            return
        end
        Say(lock and "일정을 잠갔어요. 잠시 뒤 표시가 바뀌어요." or "잠금을 풀었어요. 잠시 뒤 표시가 바뀌어요.")
        if key and DB.info[key] then DB.info[key].locked = lock or nil end
        for _, ch in pairs(DB.chars) do -- 화면에도 바로 반영
            for dk, evs in pairs(ch.events) do
                for _, e in ipairs(evs) do
                    if EventKey(dk, e.hour, e.minute, e.title, e.id) == key then e.locked = lock or nil end
                end
            end
        end
        if f:IsShown() then Refresh() end
        Reload()
        if key then GotoEvent(key) end -- 다시 열어서 서버 값으로 확인
    end

    -- 일정 삭제: 내가 만든 일정은 ContextMenuEventRemove, 초대받은 일정은 RemoveEvent(내 달력에서만 제거)
    function d.DeleteCurrent()
        if not currentLive or d.stored or not currentEv then Say("삭제할 일정의 세부 창을 먼저 열어 주세요."); return end
        local key, live, t = d.curKey, currentLive, currentEv.startTime
        local can = false
        local okc, c = pcall(C_Calendar.ContextMenuEventCanRemove, 0, live.day, live.index)
        if okc then can = c and true or false end
        if not Cal("ContextMenuSelectEvent", 0, live.day, live.index) then return end
        local done
        if can then
            done = Cal("ContextMenuEventRemove")
        else
            done = Cal("RemoveEvent")
            if done then Say("내가 만든 일정이 아니라서 내 달력에서만 제거했어요.") end
        end
        if not done then return end
        -- 화면/저장 정보에서도 바로 지움 (만든 사람이 지우면 모든 캐릭터의 저장본에서도)
        if key then
            DB.info[key] = nil; DB.roster[key] = nil; DB.memos[key] = nil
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
        if can then Say("일정을 삭제했어요.") end
        d:Hide()
        if f:IsShown() then Refresh() end
        Reload()
    end

    -- 매주 복사: 달력은 일정 생성을 빠르게 연달아 못 하므로, 한 주씩 끝나기를 기다렸다가 다음 주를 붙여 넣음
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
        if off < -1 or off > 1 then done(nil); return end -- 지금 보는 달에서 너무 멀면 건너뜀
        local before = C_Calendar.GetNumDayEvents(off, td)
        if not Cal("ContextMenuEventPaste", off, td) then done(false); return end
        CalQ.WaitIdle(function()
            C_Timer.After(1.5, function()
                if C_Calendar.GetNumDayEvents(off, td) > before then done(true); return end
                C_Timer.After(2.5, function() done(C_Calendar.GetNumDayEvents(off, td) > before) end) -- 한 번 더 확인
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
                local msg = string.format("매주 복사를 마쳤어요: %d주 성공", st.done or 0)
                if #st.failed > 0 then
                    msg = msg .. string.format(", %d주 실패(%s주차). '주간 복사'를 다시 누르면 실패한 주부터 이어서 해요.", #st.failed, table.concat(st.failed, ","))
                end
                if st.skipped > 0 then msg = msg .. string.format(" (지금 보는 달에서 먼 %d주는 건너뜀 — 달을 넘긴 뒤 다시 복사하세요)", st.skipped) end
                Say(msg)
                Reload()
                if firstOk then
                    local ty, tm, td = WeekDate(st.start, firstOk)
                    GotoEvent(EventKey(DateKey(ty, tm, td), st.start.hour, st.start.minute, st.title))
                end
                return
            end
            Say(string.format("매주 복사 %d/%d주차...", k, st.weeks))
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
        text = "'%s' 일정을 앞으로 %s주 동안 매주 같은 요일·시간에 복사할까요?\n(복사본이 실제 일정으로 만들어져요. 달력이 한 번에 하나씩만 처리해서 시간이 조금 걸려요)",
        button1 = "복사", button2 = "취소",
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
        if not currentEv or not currentLive or d.stored then Say("먼저 복사할 일정의 세부 창을 열어 주세요."); return end
        -- 지난번 복사에서 실패한 주가 남아 있으면 확인 없이 이어서 진행
        if copyState and copyState.key == d.curKey and #copyState.todo > 0 then
            copyState.live = { day = currentLive.day, index = currentLive.index }
            Say(string.format("남은 %d주를 이어서 복사해요.", #copyState.todo))
            RunCopy(copyState)
            return
        end
        local n = math.max(1, math.min(tonumber(d.weeks:GetText()) or 4, 12))
        local t = currentEv.startTime
        pendingCopy = { key = d.curKey, weeks = n, title = currentEv.title or "", live = { day = currentLive.day, index = currentLive.index },
                        start = { year = t.year, month = t.month, monthDay = t.monthDay, hour = t.hour, minute = t.minute } }
        StaticPopup_Show("WARBANDCAL_COPY", currentEv.title or "", tostring(n))
    end

    -- 새 일정을 만드는 방법들: 달력 오른쪽 위 큰 버튼, 날짜 칸 더블클릭, /wcal new
    local nb = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
    nb:SetSize(118, 26); nb:SetPoint("TOPLEFT", f, "TOPLEFT", PANEL_X + PANEL_W - 118, -75)
    nb:SetText("+ 새 일정"); nb:SetScript("OnClick", function() d.OpenEditor("new") end)
    RegFont(nb:GetFontString(), 14, "")
    for _, c in ipairs(cells) do
        c:SetScript("OnDoubleClick", function(self)
            if self.day then selDay = self.day; Refresh(); d.OpenEditor("new") end
        end)
    end
end
BuildEditor()

---------------------------------------------------------------------
-- 로그 기준 고르기 창
--  공대장이 일정 제목과 레이드 입구를 다르게 지정했을 때, 점수를 어느
--  레이드·난이도로 볼지 일정별로 직접 정해 둡니다. (DB.logOv)
---------------------------------------------------------------------
function LG.BuildPicker()
    local P = CreateFrame("Frame", "WarbandCalendarLogBase", UIParent, "BasicFrameTemplateWithInset")
    P:SetSize(560, 420)
    P:SetFrameStrata("FULLSCREEN_DIALOG")
    P:SetPoint("CENTER")
    P:SetMovable(true); P:EnableMouse(true); P:RegisterForDrag("LeftButton")
    P:SetScript("OnDragStart", P.StartMoving); P:SetScript("OnDragStop", P.StopMovingOrSizing)
    P:SetClampedToScreen(true); P:Hide()
    if P.SetTitle then P:SetTitle("로그 점수 기준") elseif P.TitleText then P.TitleText:SetText("로그 점수 기준") end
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
    PLabel("|cffffd100이 일정의 로그 점수를 어느 레이드·난이도로 볼까요?|r", 18, -118, 13, 520)

    local key, filterIdx, texAll, sel = nil, 1, {}, nil
    local PDIFF = { { name = "전체" }, { name = "신화", d = 1 }, { name = "영웅", d = 2 }, { name = "일반", d = 3 } }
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
            -- 현재 확장팩 공격대만, 같은 레이드·난이도는 한 번만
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

    Btn2("이 기준으로 저장", 18, -374, 160, function()
        if not key then P:Hide(); return end
        local t = sel and texAll[sel]
        if not t then Say("목록에서 레이드와 난이도를 먼저 골라 주세요."); return end
        DB.logOv[key] = { label = t.title, diffId = t.difficultyId }
        Say(string.format("로그 기준을 '%s' 로 정했어요.", t.title or "?"))
        P:Hide()
        if f:IsShown() then Refresh() end
        if d:IsShown() then RenderDetail() end
    end)
    Btn2("자동으로 되돌리기", 186, -374, 160, function()
        if key then DB.logOv[key] = nil; Say("로그 기준을 자동(일정에 지정된 장소)으로 되돌렸어요.") end
        P:Hide()
        if f:IsShown() then Refresh() end
        if d:IsShown() then RenderDetail() end
    end)
    Btn2("취소", 354, -374, 100, function() P:Hide() end)

    -- 상세 창의 '기준 지정' 버튼에서 열림
    d.logBtn:SetScript("OnClick", function()
        key = d.curKey
        if not key or not DB then return end
        local meta = DB.info[key]
        local ov = DB.logOv[key]
        local title = string.match(key, "^[^|]*|[^|]*|(.*)$") or ""
        title = (string.gsub(title, "|#%d+$", ""))
        who:SetText("|cffffd100" .. title .. "|r")
        local parts = {}
        parts[#parts + 1] = "일정에 지정된 장소: " .. ((meta and meta.label and meta.label ~= "" and meta.label) or "|cff999999없음|r")
        local tb = DiffIndexByText(title)
        parts[#parts + 1] = "제목에서 읽은 난이도: " .. (tb and DIFFICULTY[tb].name or "|cff999999없음|r")
        if ov then parts[#parts + 1] = "|cffffd100지금 수동 지정: " .. (ov.label or "?") .. "|r" end
        found:SetText(table.concat(parts, "\n"))

        texAll = {}
        -- 공격대만 (5인 던전은 로그 점수 기준이 아니므로 뺌)
        local ok, list = pcall(C_Calendar.EventGetTextures, 0)
        if ok and list then texAll = list end
        -- 지금 기준과 같은 항목을 미리 골라 둠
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
-- 공대 프리셋
--  자주 같이 가는 공대원 명단(+ 일정 틀)을 이름 붙여 저장해 두고,
--  새 일정을 만들거나 이미 있는 일정에 인원을 채울 때 한 번에 불러와요.
--  DB.presets = { { name, members = { { n = "이름-서버", c = 직업, r = "T/H/D", bench = true } }, tpl = {...} } }
--  설정: DB.settings.presetTpl(일정 틀도 저장), presetBench(주전/후보 나누기), presetTent(미정도 저장)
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

-- 내 계정의 캐릭터 이름(서버 빼고) → 프리셋/초대에서 자동으로 뺌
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
    local s = string.format("%s %d명  (%s %d · %s %d · %s %d)", PR.Opt("bench") and "주전" or "인원", main,
        RoleText("T"), roles.T, RoleText("H"), roles.H, RoleText("D"), roles.D)
    if PR.Opt("bench") and bench > 0 then s = s .. string.format("  ·  후보 %d명", bench) end
    return s
end

-- 초대할 이름 (같은 서버면 이름만). all = 후보까지, skip = 이미 초대된 이름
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

-- 메뉴 항목: 프리셋마다 '주전' / '전원' (후보가 있을 때만 둘로 나눔)
function PR.MenuItems(onPick)
    local items = {}
    for _, p in ipairs(PR.List()) do
        local main, bench = PR.Count(p)
        local tag = (p.tpl and PR.Opt("tpl")) and " |cff66ccff틀|r" or ""
        if PR.Opt("bench") and bench > 0 then
            items[#items + 1] = { text = string.format("%s%s  |cff9a9aa8주전 %d|r", p.name, tag, main), fn = function() onPick(p, false) end }
            items[#items + 1] = { text = string.format("%s%s  |cff9a9aa8전원 %d|r", p.name, tag, main + bench), fn = function() onPick(p, true) end }
        else
            items[#items + 1] = { text = string.format("%s%s  |cff9a9aa8%d명|r", p.name, tag, main + bench), fn = function() onPick(p, true) end }
        end
    end
    if #items == 0 then
        items[1] = { text = "|cff9a9aa8저장된 프리셋이 없어요|r", fn = function() PR.OpenManager() end }
    end
    return items
end

-- 지금 세부 창의 명단으로 프리셋 만들기 (같은 이름이 있으면 명단을 바꿈)
function PR.SaveFromDetail(name)
    name = (string.gsub(name or "", "^%s*(.-)%s*$", "%1"))
    if name == "" then Say("프리셋 이름을 입력해 주세요."); return end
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
        Say(PR.Opt("tent") and "수락·미정한 사람이 없어서 저장하지 않았어요." or "수락한 사람이 없어서 저장하지 않았어요.")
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
    for _, m in ipairs(members) do -- 예전에 정해 둔 역할·후보 표시는 유지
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
    Say(string.format("프리셋 '%s' 를 저장했어요. %s", name, PR.Summary(p)))
    if PR.M and PR.M:IsShown() then PR.M.Refresh() end
end

StaticPopupDialogs["WARBANDCAL_PRESET_NAME"] = {
    text = "이 일정의 %s 명단을 프리셋으로 저장해요.\n프리셋 이름 (같은 이름이 있으면 명단을 바꿔요):",
    button1 = "저장", button2 = "취소", hasEditBox = 1, maxLetters = 40,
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

-- 세부 창 버튼 두 개: 이 명단을 프리셋으로 / 프리셋 인원 초대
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
    d.presetSave = DBtn("이 명단을 프리셋으로", 16, 176, function()
        local dlg = StaticPopup_Show("WARBANDCAL_PRESET_NAME", PR.Opt("tent") and "수락·미정" or "수락")
        if dlg then
            local eb = dlg.editBox or dlg.EditBox
            if eb then eb:SetText(d.curTitle or ""); eb:HighlightText() end
        end
    end)
    d.presetInv = DBtn("프리셋 인원 초대", 198, 182, function()
        local items = PR.MenuItems(function(p, all)
            -- 이미 초대된 사람은 빼고 초대
            local skip = {}
            for _, q in ipairs(d.curList or {}) do
                if q.full then skip[q.full] = true end
                if q.name then skip[q.name] = true end
                local base = string.match(q.full or "", "^(.-)%-")
                if base then skip[base] = true end
            end
            local names = PR.InviteNames(p, all, skip)
            if #names == 0 then Say("프리셋 인원이 모두 이미 초대돼 있어요."); return end
            d.InviteNames(names)
        end)
        items[#items + 1] = { text = "|cffffd100프리셋 관리…|r", fn = function() PR.OpenManager() end }
        ShowMenu(d.presetInv, items, 280)
    end)
end
PR.BuildDetailButtons()

-- 프리셋 관리 창
function PR.Build()
    local M = CreateFrame("Frame", "WarbandCalendarPresets", UIParent, "BasicFrameTemplateWithInset")
    PR.M = M
    M:SetSize(660, 540); M:SetPoint("CENTER"); M:SetFrameStrata("DIALOG")
    M:SetMovable(true); M:EnableMouse(true); M:RegisterForDrag("LeftButton"); M:SetClampedToScreen(true)
    M:SetScript("OnDragStart", M.StartMoving); M:SetScript("OnDragStop", M.StopMovingOrSizing)
    M:Hide()
    if M.SetTitle then M:SetTitle("공대 프리셋") elseif M.TitleText then M.TitleText:SetText("공대 프리셋") end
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

    local cur -- 지금 고른 프리셋
    L("|cffffd100프리셋|r", 18, -36, 15)
    local plist = MakeListBox(M, 210, 15, 22)
    plist:SetPoint("TOPLEFT", M, "TOPLEFT", 18, -60)
    B("새 프리셋", 18, -404, 102, function()
        local n, i = "새 프리셋", 1
        while PR.Find(n) do i = i + 1; n = "새 프리셋 " .. i end
        local p = { name = n, members = {}, updated = time() }
        table.insert(PR.List(), p); cur = p; M.Refresh()
    end)
    B("|cffff6060삭제|r", 126, -404, 102, function()
        if not cur then return end
        for i, p in ipairs(PR.List()) do if p == cur then table.remove(PR.List(), i); break end end
        Say("프리셋 '" .. cur.name .. "' 를 지웠어요."); cur = nil; M.Refresh()
    end)
    local hint = L("|cff9a9aa8일정 세부 창의 '이 명단을 프리셋으로'|r\n|cff9a9aa8로도 만들 수 있어요.|r", 18, -440, 11)
    hint:SetWidth(220); hint:SetWordWrap(true)

    local RX2 = 250
    L("이름", RX2, -40, 13)
    local nameEB = E(RX2 + 34, -36, 220)
    nameEB:SetScript("OnEnterPressed", function(self)
        local n = (string.gsub(self:GetText() or "", "^%s*(.-)%s*$", "%1"))
        self:ClearFocus()
        if not cur or n == "" or n == cur.name then return end
        if PR.Find(n) then Say("같은 이름의 프리셋이 이미 있어요."); self:SetText(cur.name); return end
        cur.name = n; M.Refresh()
    end)
    L("|cff9a9aa8엔터로 바꿔요|r", RX2 + 268, -41, 11)
    local sum = L("", RX2, -72, 13, 390)
    local tplFS = L("", RX2, -96, 12, 296)
    local tplClear = B("틀 지우기", RX2 + 300, -91, 90, function()
        if cur then cur.tpl = nil; M.Refresh() end
    end)

    L("|cffffd100공대원|r  |cff9a9aa8(누르면 역할·주전/후보·빼기)|r", RX2, -124, 13)
    local mlist = MakeListBox(M, 390, 12, 22)
    mlist:SetPoint("TOPLEFT", M, "TOPLEFT", RX2, -146)

    L("이름 추가 (쉼표로 여러 명, 다른 서버는 이름-서버)", RX2, -428, 12)
    local addEB = E(RX2, -448, 300)
    local function AddNames()
        if not cur then Say("먼저 왼쪽에서 프리셋을 고르거나 새로 만드세요."); return end
        local have, n = {}, 0
        for _, m in ipairs(cur.members) do have[m.n] = true end
        for nm in string.gmatch(addEB:GetText() or "", "[^,;%s]+") do
            local full = FullName(nm)
            if not have[full] then have[full] = true; cur.members[#cur.members + 1] = { n = full }; n = n + 1 end
        end
        addEB:SetText(""); addEB:ClearFocus()
        if n > 0 then Say(n .. "명을 추가했어요.") end
        M.Refresh()
    end
    addEB:SetScript("OnEnterPressed", AddNames)
    B("추가", RX2 + 312, -447, 78, AddNames)
    B("닫기", 548, -496, 92, function() M:Hide() end)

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
            items[#items + 1] = { text = ((m.r == code) and "|cffffd100● |r" or "") .. RoleText(code) .. " 으로",
                                  fn = function() m.r = code; M.Refresh() end }
        end
        items[#items + 1] = { text = "역할 없음", fn = function() m.r = nil; M.Refresh() end }
        if PR.Opt("bench") then
            items[#items + 1] = { text = m.bench and "주전으로 올리기" or "후보로 내리기",
                                  fn = function() m.bench = (not m.bench) or nil; M.Refresh() end }
        end
        items[#items + 1] = { text = "|cffff6060명단에서 빼기|r", fn = function()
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
            items[#items + 1] = { text = p.name .. "  |cff9a9aa8" .. #p.members .. "명|r", value = i }
            if p == cur then sel = i end
        end
        if not sel and #items > 0 then cur = PR.List()[1]; sel = 1 end
        plist:SetItems(items, sel)
        if not cur then
            nameEB:SetText(""); sum:SetText("|cff9a9aa8왼쪽 아래 '새 프리셋'으로 만들어 보세요.|r")
            tplFS:SetText(""); tplClear:Hide(); mlist:SetItems({}, nil)
            return
        end
        if not nameEB:HasFocus() then nameEB:SetText(cur.name) end
        sum:SetText(PR.Summary(cur))
        local t = cur.tpl
        if PR.Opt("tpl") and t then
            local idx = (t.diffId and DIFF_BY_ID[t.diffId]) or DiffIndexByText(t.label)
            tplFS:SetText(string.format("일정 틀: %s%s%s",
                (t.title and t.title ~= "") and ("'" .. t.title .. "'  ") or "",
                t.label and (LG.RaidBase(t.label) .. (idx and (" " .. DIFFICULTY[idx].name) or "") .. "  ") or "",
                t.hour and string.format("%02d:%02d", t.hour, t.minute or 0) or ""))
            tplClear:Show()
        else
            tplFS:SetText(PR.Opt("tpl") and "|cff9a9aa8일정 틀 없음 (세부 창에서 저장하면 같이 들어가요)|r" or "")
            tplClear:Hide()
        end
        local mi = {}
        for _, e in ipairs(Sorted(cur)) do
            local m = e.m
            local role = m.r and ("|cff" .. ROLE_HEX[m.r] .. "[" .. ROLE_NAMES[m.r] .. "]|r ") or "|cff666670[ - ]|r "
            local bench = (m.bench and PR.Opt("bench")) and "  |cff9a9aa8(후보)|r" or ""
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
-- 알림 / 리마인더
--  · 응답(수락/미정/거절)하지 않은 일정: 로그인 요약, 새 초대, 시작 24시간/3시간 전
--  · 내가 수락/미정한 일정: 시작 60분/10분 전 (/wcal alert lead 60 10 으로 변경)
--  · 미니맵 버튼에 미응답 일정 수 표시
---------------------------------------------------------------------
local DEFAULT_LEAD = { 10, 60 }   -- 분 (오름차순)
local NAG_MIN = { 180, 1440 }     -- 미응답 일정: 시작 3시간 전, 24시간 전
local WINDOW_DAYS = 14

local function Lead()
    local l = DB.settings.lead
    return (l and #l > 0) and l or DEFAULT_LEAD
end

local function Nag()
    local l = DB.settings.nag
    return (l and #l > 0) and l or NAG_MIN
end

-- 달력의 시각은 '서버 시각'이라 내 컴퓨터 시각과의 차이를 보정 (15분 단위로 반올림)
local function RealmOffset()
    local c = C_DateAndTime.GetCurrentCalendarTime()
    local asLocal = time({ year = c.year, month = c.month, day = c.monthDay, hour = c.hour, min = c.minute, sec = 0 })
    local off = asLocal - GetServerTime()
    return math.floor(off / 900 + 0.5) * 900
end

-- 저장된 모든 캐릭터의 앞으로의 일정을 (시간+제목) 기준으로 합침
local function UpcomingEvents(days)
    local now = time()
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
-- 오른쪽 패널의 '다가오는 일정' 탭에서도 같은 목록을 씁니다
f.Upcoming = UpcomingEvents

local function EvLabel(ev)
    local idx = LG.Diff(ev.key, DB.info[ev.key], ev.title)
    local dn = idx and (" (" .. DIFFICULTY[idx].name .. ")") or ""
    return string.format("%d/%d %02d:%02d %s%s", ev.month, ev.day, ev.hour, ev.minute, DispTitle(ev), dn)
end

local function Human(sec)
    local m = math.floor(sec / 60 + 0.5)
    if m >= 60 then return string.format("%d시간 %d분", math.floor(m / 60), m % 60) end
    return string.format("%d분", math.max(m, 0))
end

local function WhoLine(ev, want)
    local parts = {}
    for _, c in ipairs(ev.chars) do
        if Kind(c.status) == want then parts[#parts + 1] = ColoredName(c.name, c.class) end
    end
    return table.concat(parts, ", ")
end

-- 화면 알림창 (왼쪽 클릭: 해당 날짜 열기, 오른쪽 클릭: 닫기)
local alertQueue, alertToken = {}, 0
local ALERT_GRAY = { 0.62, 0.62, 0.68 }
-- 응답 상태 알약: { 글자, r, g, b }
local PILL = {
    pending = { "응답 필요", 1.00, 0.30, 0.30 },
    accept = { "참가 예정", 0.30, 1.00, 0.30 },
    tentative = { "미정", 1.00, 0.65, 0.15 },
}

local function Mix(a, b, t) return a + (b - a) * t end

-- 알림 모양 (설정 창에서 미리보기를 보며 고를 수 있음)
local ALERT_STYLES = {
    modern  = { name = "모던",   w = 560, h = 82, edge = 0, topLine = 3, bar = 0, icon = 36, iconPad = 4,
                titleSize = 16, textSize = 13, flags = "", timer = 2, bgMix = 0.10, glow = 0,    halo = 0 },
    classic = { name = "클래식", w = 580, h = 86, edge = 2, topLine = 0, bar = 7, icon = 46, iconPad = 3,
                titleSize = 17, textSize = 14, flags = "OUTLINE", timer = 3, bgMix = 0.14, glow = 0.14, halo = 0 },
    minimal = { name = "미니멀", w = 440, h = 52, edge = 0, topLine = 0, bar = 5, icon = 0,  iconPad = 0,
                titleSize = 14, textSize = 12, flags = "OUTLINE", timer = 2, bgMix = 0.10, glow = 0,    halo = 0, oneLine = true },
    neon    = { name = "네온",   w = 580, h = 86, edge = 2, topLine = 0, bar = 0, icon = 46, iconPad = 3,
                titleSize = 17, textSize = 14, flags = "OUTLINE", timer = 3, bgMix = 0.22, glow = 0.28, halo = 0.30 },
}
local ALERT_ORDER = { "modern", "classic", "minimal", "neon" }

-- 알림창 한 개를 만드는 공장 (실제 알림창과 설정 창의 미리보기가 같은 코드를 씀)
local function MakeAlert(parent, name, clickable)
    local fr = CreateFrame(clickable and "Button" or "Frame", name, parent)
    fr:SetSize(560, 82)
    if clickable then fr:RegisterForClicks("LeftButtonUp", "RightButtonUp") end

    fr.halo = fr:CreateTexture(nil, "BACKGROUND", nil, -3)       -- 바깥 은은한 빛
    fr.halo:SetPoint("TOPLEFT", -5, 5); fr.halo:SetPoint("BOTTOMRIGHT", 5, -5)
    fr.edge = {}                                                 -- 테두리 4변
    for i = 1, 4 do fr.edge[i] = fr:CreateTexture(nil, "BACKGROUND", nil, -2) end
    fr.edge[1]:SetPoint("TOPLEFT", -1, 1);     fr.edge[1]:SetPoint("TOPRIGHT", 1, 1)
    fr.edge[2]:SetPoint("BOTTOMLEFT", -1, -1); fr.edge[2]:SetPoint("BOTTOMRIGHT", 1, -1)
    fr.edge[3]:SetPoint("TOPLEFT", -1, 1);     fr.edge[3]:SetPoint("BOTTOMLEFT", -1, -1)
    fr.edge[4]:SetPoint("TOPRIGHT", 1, 1);     fr.edge[4]:SetPoint("BOTTOMRIGHT", 1, -1)
    fr.bg = fr:CreateTexture(nil, "BACKGROUND")
    fr.bg:SetAllPoints(); fr.bg:SetColorTexture(0.07, 0.07, 0.10, 0.97)
    fr.glow = fr:CreateTexture(nil, "BORDER")                    -- 위쪽의 은은한 빛
    fr.glow:SetPoint("TOPLEFT"); fr.glow:SetPoint("TOPRIGHT"); fr.glow:SetHeight(28)
    fr.topLine = fr:CreateTexture(nil, "ARTWORK")                -- 위쪽 강조선
    fr.topLine:SetPoint("TOPLEFT"); fr.topLine:SetPoint("TOPRIGHT")
    fr.bar = fr:CreateTexture(nil, "ARTWORK")                    -- 왼쪽 띠
    fr.bar:SetPoint("TOPLEFT"); fr.bar:SetPoint("BOTTOMLEFT")
    fr.iconEdge = fr:CreateTexture(nil, "ARTWORK")
    fr.cal = MakeCalIcon(fr, 36)
    fr.pillBg = fr:CreateTexture(nil, "ARTWORK")
    fr.pill = FS(fr, 12, "CENTER")
    fr.title = FS(fr, 16, "LEFT"); fr.title:SetWordWrap(false)
    fr.text = FS(fr, 13, "LEFT")
    fr.text:SetJustifyV("TOP")
    fr.timer = fr:CreateTexture(nil, "OVERLAY")                  -- 남은 시간 막대
    fr.timer:SetPoint("BOTTOMLEFT", 0, 0)

    -- 모양(크기/배치/글자) 적용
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

    -- 색과 내용 채우기 (a = { kind, color, title, text })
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
    -- 부드럽게 나타나고(0.25초) 사라지며(0.4초), 아래 막대가 남은 시간을 보여줌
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
    { key = "READY_CHECK", name = "준비 확인", id = 8960 },
    { key = "RAID_WARNING", name = "레이드 경고", id = 8959 },
    { key = "ALARM_CLOCK_WARNING_3", name = "알람", id = 12867 },
    { key = "TELL_MESSAGE", name = "귓속말", id = 3081 },
    { key = "OFF", name = "끔" },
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

-- 알림 색: 신화 = 주황, 영웅 = 보라, 일반 = 파랑. 미정 응답이거나 난이도를 알 수 없으면 회색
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

-- 미니맵 버튼의 미응답 개수
mm.count = FS(mm, 13, "CENTER")
mm.count:SetPoint("TOPRIGHT", mm, "TOPRIGHT", 5, 3)
mm.count:SetTextColor(1, 0.25, 0.25)
local function UpdateBadge(n)
    mm.count:SetText((n and n > 0 and not DB.settings.alertsOff) and tostring(n) or "")
end

-- 헤더의 알림 켜기/끄기 버튼
local alertBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
alertBtn:SetSize(84, 28)
alertBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X + 72, -38)
local function UpdateAlertButton()
    alertBtn:SetText(DB and DB.settings.alertsOff and "알림: 끔" or "알림: 켬")
end

-- 같은 알림을 한 번만: ascending 임계값(분) 중 지금 해당하는 가장 작은 값을 찾아 반환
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
    local quiet = not summaryDone          -- 접속 직후 첫 확인은 개별 알림 대신 요약 한 번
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
                        Notify("pending", "새 일정 초대", EvLabel(ev) .. " · 아직 응답하지 않았어요\n초대받은 캐릭터: " .. WhoLine(ev, "pending"), ev)
                    end
                end
                local hit = Due(ev, "U", Nag(), untilSec)
                if hit and not quiet then
                    Notify("pending", "응답하지 않은 일정", EvLabel(ev) .. " · " .. Human(untilSec) .. " 후 시작\n초대받은 캐릭터: " .. WhoLine(ev, "pending"), ev)
                end
                -- 반복 알림: 설정한 분마다 다시 알림 (0이면 사용 안 함)
                local rep = DB.settings.repeatMin or 0
                if rep > 0 and not quiet then
                    local rk = ev.key .. "#R"
                    local last = DB.settings.fired[rk]
                    if not last then
                        DB.settings.fired[rk] = time()
                    elseif time() - last >= rep * 60 and not hit then
                        DB.settings.fired[rk] = time()
                        Notify("pending", "응답하지 않은 일정", EvLabel(ev) .. " · " .. Human(untilSec) .. " 후 시작\n초대받은 캐릭터: " .. WhoLine(ev, "pending"), ev)
                    end
                end
            elseif kind == "accept" or kind == "tentative" then
                local hit = Due(ev, "L", Lead(), untilSec)
                if hit then
                    local who = WhoLine(ev, kind)
                    Notify(kind, "일정 시작 임박 (" .. Human(untilSec) .. " 후)",
                        EvLabel(ev) .. (who ~= "" and ("\n참가: " .. who) or ""), ev)
                end
            end
        end
    end
    -- 응답한(수락/미정) 일정끼리 시간이 겹치면 한 번 경고
    for i = 1, #attend do
        for j = i + 1, #attend do
            local a, b = attend[i], attend[j]
            local tag = a.key .. "#O#" .. b.key
            if a.ts == b.ts and not DB.settings.alertsOff and not DB.settings.fired[tag] then
                DB.settings.fired[tag] = time()
                Notify("tentative", "응답한 일정이 겹쳐요", EvLabel(a) .. "\n" .. EvLabel(b), a)
            end
        end
    end
    DB.settings.seenInit = true

    -- 접속 직후 요약
    if quiet and not DB.settings.alertsOff then
        summaryDone = true
        if #pending > 0 then
            local lines = {}
            for i = 1, math.min(#pending, 3) do lines[#lines + 1] = EvLabel(pending[i]) end
            Notify("pending", "응답하지 않은 일정 " .. #pending .. "개",
                table.concat(lines, "\n") .. (#pending > 3 and ("\n외 " .. (#pending - 3) .. "개") or ""), pending[1], 0)
        end
        for _, ev in ipairs(today) do
            Say("앞으로 24시간 안의 참가 일정: " .. EvLabel(ev) .. " (" .. WhoLine(ev, MyKind(ev)) .. ")")
        end
    end

    UpdateBadge(#pending)

    -- 오래된 알림 기록 정리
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
-- 설정 창: 알림 주기/소리, UI 크기, 글꼴, 배경색
---------------------------------------------------------------------
-- 설정 창은 별도 함수 안에서 만들고(함수마다 지역 변수 200개 제한이 따로 있음),
-- 바깥(이벤트/슬래시)에서 쓰는 것만 이름을 내보냄
local S, ApplyAll, ApplyScale
local function BuildSettings()
local BG_DARKEN = 0.26 -- 견본 색을 이만큼 어둡게 해서 창 배경으로 씀 (글자가 잘 보이도록)
local BG_PRESETS = {
    { "남색", 0.25, 0.28, 0.58 }, { "검정", 0.00, 0.00, 0.00 }, { "회색", 0.55, 0.55, 0.58 }, { "갈색", 0.55, 0.34, 0.17 },
    { "녹색", 0.20, 0.60, 0.30 }, { "보라", 0.50, 0.28, 0.72 }, { "빨강", 0.70, 0.20, 0.22 }, { "청록", 0.15, 0.55, 0.60 },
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

-- 글꼴 후보: 게임이 쓰는 글꼴들 (클라이언트 언어에 맞는 경로가 자동으로 들어감)
local FONT_CHOICES = {}
local function AddFont(name, path)
    if not path or path == "" then return end
    for _, c in ipairs(FONT_CHOICES) do if c.path == path then return end end
    FONT_CHOICES[#FONT_CHOICES + 1] = { name = name, path = path }
end
AddFont("게임 기본", STANDARD_TEXT_FONT)
AddFont("굵은 글꼴", UNIT_NAME_FONT)
AddFont("데미지 글꼴", DAMAGE_TEXT_FONT)
AddFont("이름표 글꼴", NAMEPLATE_FONT)

S = CreateFrame("Frame", "WarbandCalendarSettings", UIParent, "BasicFrameTemplateWithInset")
S:SetSize(840, 880)
S:SetPoint("CENTER", 0, 30)
S:SetFrameStrata("DIALOG")
S:SetMovable(true); S:EnableMouse(true); S:SetClampedToScreen(true)
S:RegisterForDrag("LeftButton")
S:SetScript("OnDragStart", S.StartMoving)
S:SetScript("OnDragStop", S.StopMovingOrSizing)
S:Hide()
if S.SetTitle then S:SetTitle("Warband Calendar 설정") elseif S.TitleText then S.TitleText:SetText("Warband Calendar 설정") end
tinsert(UISpecialFrames, "WarbandCalendarSettings")

local sBgFrame = CreateFrame("Frame", nil, S)
sBgFrame:SetPoint("TOPLEFT", S, "TOPLEFT", 6, -26)
sBgFrame:SetPoint("BOTTOMRIGHT", S, "BOTTOMRIGHT", -6, 6)
local sBg = sBgFrame:CreateTexture(nil, "BACKGROUND")
sBg:SetAllPoints()
sBg:SetColorTexture(DEFAULT_BG[1], DEFAULT_BG[2], DEFAULT_BG[3], DEFAULT_BG[4])
-- 글자는 배경 프레임 위에 그려지도록 별도 프레임에
local sui = CreateFrame("Frame", nil, S)
sui:SetAllPoints()
if S.Inset then S.Inset:Hide() end
S.sliders, S.edits = {}, {}

local fontTester = S:CreateFontString(nil, "OVERLAY") -- 글꼴 경로가 유효한지 확인용

-- 테마 / 글꼴 / 배율 적용
local function ApplyTheme()
    local c = BgColor()
    local r, g, b, a = c[1], c[2], c[3], c[4] or 0.97
    bgDark:SetColorTexture(r, g, b, a)
    dBg:SetColorTexture(r, g, b, a)
    sBg:SetColorTexture(r, g, b, a)
    menu.bg:SetColorTexture(Cl(r + 0.02), Cl(g + 0.02), Cl(b + 0.03), 0.98)
    alert.bg:SetColorTexture(r, g, b, 0.97)
    for _, cell in ipairs(cells) do
        cell.bg:SetColorTexture(Cl(r + 0.07), Cl(g + 0.07), Cl(b + 0.09), 1)
        cell.edge:SetColorTexture(Cl(r + 0.28), Cl(g + 0.28), Cl(b + 0.33), 1)
    end
end

local function ApplyFonts()
    for _, r in ipairs(FONT_REG) do pcall(r.fs.SetFont, r.fs, FONT, r.size + FSIZE, r.flags) end
end

-- 글꼴 파일 경로가 실제로 쓸 수 있는지 확인 (잘못된 값이면 SetFont가 오류를 내므로 pcall로 감쌈)
local function FontWorks(path)
    local ok, res = pcall(fontTester.SetFont, fontTester, path, 12, "")
    return ok and res ~= false
end

-- 입력값 해석: 'GameFontWhite' 같은 게임 글꼴 이름이면 그 글꼴이 쓰는 파일 경로로 바꿔 줌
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
        Say("글꼴을 불러올 수 없어요: " .. tostring(input) .. "  (글꼴 파일 경로 예: Fonts\\2002B.TTF, 또는 게임 글꼴 이름 예: GameFontNormal)")
        return false
    end
    DB.settings.font = path
    FONT = path or STANDARD_TEXT_FONT
    ApplyFonts()
    return true
end

function ApplyAll()
    -- 저장된 글꼴이 더 이상 쓸 수 없으면(파일 삭제 등) 기본 글꼴로 되돌림
    if DB.settings.font and not FontWorks(DB.settings.font) then
        Say("저장된 글꼴을 불러올 수 없어 기본 글꼴로 되돌렸어요: " .. tostring(DB.settings.font))
        DB.settings.font = nil
    end
    FONT = DB.settings.font or STANDARD_TEXT_FONT
    FSIZE = DB.settings.fsize or 0
    ApplyScale(); ApplyFonts(); ApplyTheme()
end

-- 위젯 도우미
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

-- 템플릿 없이 만든 슬라이더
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
    local isInt = string.find(fmt, "%%d") ~= nil -- %d 서식은 정수만 받으므로 반올림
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

-- ===== 왼쪽: 알림 =====
SLabel("|cffffd100알림|r", 24, -40, 16)
S.alertBtn = SButton("", 24, -66, 150, function()
    DB.settings.alertsOff = not DB.settings.alertsOff
    UpdateAlertButton(); S.Refresh(); pcall(CheckReminders)
end)

SLabel("참가 일정 알림 (시작 N분 전, 쉼표로 구분)", 24, -108)
S.leadEdit = SEdit(24, -130, 220, function() return FormatList(Lead()) end, function(t)
    local l = ParseList(t)
    if l then DB.settings.lead = l else Say("숫자를 입력해 주세요. 예: 60, 10") end
    S.Refresh()
end)

SLabel("응답하지 않은 일정 알림 (시작 N분 전)", 24, -172)
S.nagEdit = SEdit(24, -194, 220, function() return FormatList(Nag()) end, function(t)
    local l = ParseList(t)
    if l then DB.settings.nag = l else Say("숫자를 입력해 주세요. 예: 1440, 180") end
    S.Refresh()
end)

SLabel("응답하지 않은 일정 반복 알림 (N분마다, 0이면 사용 안 함)", 24, -236)
S.repeatEdit = SEdit(24, -258, 100, function() return tostring(DB.settings.repeatMin or 0) end, function(t)
    local v = tonumber(t)
    if v and v >= 0 then DB.settings.repeatMin = math.floor(v) else Say("0 이상의 숫자를 입력해 주세요.") end
    S.Refresh()
end)

S.secSlider = SSlider(24, -308, 370, "알림창 표시 시간", 5, 30, 1, "%d초",
    function() return DB.settings.alertSecs or 12 end,
    function(v) DB.settings.alertSecs = v end)

SLabel("알림 소리", 24, -370)
S.soundList = MakeListBox(S, 240, 5, 22)
S.soundList:SetPoint("TOPLEFT", S, "TOPLEFT", 24, -392)
S.soundItems = {}
for _, so in ipairs(SOUNDS) do S.soundItems[#S.soundItems + 1] = { text = so.name, value = so.key } end
S.soundList.onSelect = function(key)
    DB.settings.soundKey = key
    PlayKey(key) -- 고르면 바로 들려줌
    S.Refresh()
end
local testStep = 0
local function TestAlert()
    testStep = testStep % 4 + 1
    local styles = {
        { 1, "pending", "신화" }, { 2, "accept", "영웅" }, { 3, "pending", "일반" }, { 0, "tentative", "미정 / 난이도 미확정" },
    }
    local st = styles[testStep]
    Notify(st[2], st[1] > 0 and "알림 테스트" or ("알림 테스트 (" .. st[3] .. ")"),
        "누를 때마다 난이도별 색이 바뀌어요.\n왼쪽 클릭: 달력 열기 · 오른쪽 클릭: 닫기", nil, st[1])
end
S.TestAlert = TestAlert
S.testBtn = SButton("알림 테스트", 272, -392, 130, TestAlert)

-- ===== 오른쪽: 화면 =====
SLabel("|cffffd100화면|r", 440, -40, 16)
S.scaleSlider = SSlider(440, -70, 370, "UI 크기 (배율)", 0.6, 2.0, 0.05, "%.2f",
    function() return DB.settings.scale or 1 end,
    function(v) DB.settings.scale = v; ApplyScale() end)
S.fsizeSlider = SSlider(440, -122, 370, "글자 크기 보정", -2, 6, 1, "%d",
    function() return DB.settings.fsize or 0 end,
    function(v) DB.settings.fsize = v; FSIZE = v; ApplyFonts() end)

SLabel("전체 UI 글꼴", 440, -178)
S.fontList = MakeListBox(S, 370, 4, 22)
S.fontList:SetPoint("TOPLEFT", S, "TOPLEFT", 440, -200)
S.fontList.onSelect = function(path)
    SetFontPath(path ~= STANDARD_TEXT_FONT and path or nil)
    S.Refresh()
end

SLabel("글꼴 파일 경로 직접 입력 (비우면 기본, 엔터로 적용)", 440, -300)
S.fontEdit = SEdit(440, -322, 370, function() return DB.settings.font or "" end, function(t)
    SetFontPath(t)
    S.Refresh()
end)

SLabel("배경색", 440, -364)
S.swatches = {}
for i, p in ipairs(BG_PRESETS) do
    local row, col = math.floor((i - 1) / 4), (i - 1) % 4
    local b = CreateFrame("Button", nil, S)
    b:SetSize(90, 30); b:SetPoint("TOPLEFT", S, "TOPLEFT", 440 + col * 96, -386 - row * 36)
    local e = b:CreateTexture(nil, "BACKGROUND")      -- 선택 표시용 테두리
    e:SetPoint("TOPLEFT", -2, 2); e:SetPoint("BOTTOMRIGHT", 2, -2); e:SetColorTexture(0.35, 0.35, 0.35, 1)
    local t = b:CreateTexture(nil, "BORDER")          -- 이름에 맞는 실제 색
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
S.aSlider = SSlider(440, -466, 370, "배경 불투명도", 50, 100, 1, "%d%%",
    function() return math.floor(Cl(BgColor()[4] or 0.97) * 100 + 0.5) end,
    function(v) BgMut()[4] = v / 100; ApplyTheme() end)

-- ===== 알림 모양 (미리보기) =====
SLabel("|cffffd100알림 모양 (미리보기)|r", 24, -526, 16)
S.styleBtns = {}
for i, key in ipairs(ALERT_ORDER) do
    S.styleBtns[i] = SButton(ALERT_STYLES[key].name, 24 + (i - 1) * 104, -554, 98, function()
        DB.settings.alertStyle = key
        S.Refresh()
    end)
end
local pvDiff, pvKind = 1, 1 -- 미리보기에 쓰는 난이도 / 응답 상태
local PV_DIFFS = { { 1, "신화" }, { 2, "영웅" }, { 3, "일반" }, { 0, "난이도 미확정(회색)" } }
local PV_KINDS = { { "pending", "응답 필요" }, { "accept", "참가 예정" }, { "tentative", "미정(회색)" } }
S.pvDiffBtn = SButton("", 440, -554, 200, function() pvDiff = pvDiff % #PV_DIFFS + 1; S.Refresh() end)
S.pvKindBtn = SButton("", 648, -554, 160, function() pvKind = pvKind % #PV_KINDS + 1; S.Refresh() end)

local preview = MakeAlert(S, nil, false)
preview:SetPoint("TOP", S, "TOP", 0, -596)
S.preview = preview
preview.t0 = GetTime()
preview:SetScript("OnUpdate", function(self) -- 미리보기에서도 남은 시간 막대가 움직임
    local t = (GetTime() - self.t0) % 6
    self.timer:SetWidth(math.max(1, self.st.w * (1 - t / 6)))
end)

local function RefreshPreview()
    local key = DB.settings.alertStyle or "modern"
    local dsel, ksel = PV_DIFFS[pvDiff], PV_KINDS[pvKind]
    local color, dname = AlertColor(ksel[1], nil, dsel[1])
    preview:Layout(key)
    preview:Fill({ kind = ksel[1], color = color, title = AlertTitle(color, dname, "일정 시작 임박 (50분 후)"),
                   text = "11/2 20:00 화요 공대 (신화)\n참가: 캐릭터A, 캐릭터B" })
    S.pvDiffBtn:SetText("미리보기 난이도: " .. dsel[2])
    S.pvKindBtn:SetText("상태: " .. ksel[2])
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
    Say("설정을 기본값으로 되돌렸어요.")
end
-- ===== 프리셋 =====
SLabel("|cffffd100공대 프리셋|r", 24, -716, 16)
local function PresetToggle(key, x, w, onText, offText)
    local b = SButton("", x, -744, w, function()
        DB.settings[key] = (DB.settings[key] == false) and nil or false
        S.Refresh()
        if PR.M and PR.M:IsShown() then PR.M.Refresh() end
    end)
    b.key, b.onText, b.offText = key, onText, offText
    S.presetBtns = S.presetBtns or {}
    S.presetBtns[#S.presetBtns + 1] = b
    return b
end
PresetToggle("presetTpl", 24, 250, "일정 틀도 저장: |cff6fdc8c켬|r", "일정 틀도 저장: |cffff6060끔|r")
PresetToggle("presetBench", 282, 250, "주전/후보 나누기: |cff6fdc8c켬|r", "주전/후보 나누기: |cffff6060끔|r")
PresetToggle("presetTent", 540, 270, "명단 저장 인원: |cff6fdc8c수락 + 미정|r", "명단 저장 인원: |cffffd100수락만|r")
SLabel("|cff9a9aa8일정 틀 = 제목·레이드·난이도·시간·설명. 새 일정에서 프리셋을 고르면 같이 채워져요. "
    .. "주전/후보를 나누면 '주전만 / 전원' 을 골라 초대할 수 있어요.|r", 24, -778, 11):SetWidth(790)
SButton("프리셋 관리 열기", 24, -798, 170, function() PR.OpenManager() end)

SButton("기본값으로 초기화", 24, -840, 170, ResetSettings)
SButton("닫기", 690, -840, 120, function() S:Hide() end)

function S.Refresh()
    if not DB then return end
    S.alertBtn:SetText(DB.settings.alertsOff and "알림: 끔" or "알림: 켬")
    S.soundList:SetItems(S.soundItems, SoundKey())
    local cur, items, known = DB.settings.font or STANDARD_TEXT_FONT, {}, false
    for _, c in ipairs(FONT_CHOICES) do
        items[#items + 1] = { text = c.name .. "   |cff888888" .. c.path .. "|r", value = c.path }
        if c.path == cur then known = true end
    end
    if not known then items[#items + 1] = { text = "사용자 지정   |cff888888" .. cur .. "|r", value = cur } end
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
end
S:SetScript("OnShow", function()
    local h = UIParent:GetHeight() or 1080
    S:SetScale(math.min(1, (h * 0.96) / 880)) -- 화면이 낮으면 창을 줄여서 전부 보이게
    S.Refresh()
end)
end -- BuildSettings
BuildSettings()

function ToggleSettings() S:SetShown(not S:IsShown()) end

-- 헤더의 설정 버튼
local cfgBtn = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
cfgBtn:SetSize(64, 28)
cfgBtn:SetPoint("TOPLEFT", f, "TOPLEFT", GRID_X + 162, -38)
cfgBtn:SetText("설정")
cfgBtn:SetScript("OnClick", function() ToggleSettings() end)

-- 버튼/입력창 글꼴도 설정에 맞춰 바뀌도록 등록
for _, w in ipairs({ prev, nextBtn, todayBtn, alertBtn, cfgBtn, pm.save, pm.del,
                     d.memoSave, d.memoDel, d.accept, d.tent, d.decline, d.invite, d.lock, d.delete }) do
    RegFont(w:GetFontString(), 13, "")
end

---------------------------------------------------------------------
-- 이벤트 / 슬래시 명령
---------------------------------------------------------------------
f:RegisterEvent("ADDON_LOADED")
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
            DB.info = DB.info or {}     -- 일정 키 → { label, diffId, etype }
            DB.roster = DB.roster or {} -- 일정 키 → { updated, list = { {n, c, s} } }
            DB.memos = DB.memos or {}   -- 일정 키 → 내 개인 메모
            DB.logOv = DB.logOv or {}   -- 일정 키 → { label, diffId } 수동 지정한 로그 기준
            DB.seen = DB.seen or {}     -- 이미 알려 준 미응답 일정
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
        C_Calendar.OpenCalendar() -- 로드되면 CALENDAR_UPDATE_EVENT_LIST가 옴
        C_Timer.NewTicker(30, function() pcall(CheckReminders); UpdateMinimapDay() end) -- 30초마다 리마인더 확인, 날짜 갱신
        return
    end
    if not DB then return end

    -- 백그라운드 보강으로 열린 일정은 난이도/참가자만 읽고 닫음
    if event == "CALENDAR_OPEN_EVENT" and busy then
        if not busy.opened then busy.opened = true; FinishEnrich() end
        return
    end

    -- 창이 닫혀 있어도 접속한 캐릭터의 일정은 항상 저장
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
            Say(DB.settings.soundKey == "OFF" and "알림 소리 끔" or "알림 소리 켬")
        elseif sub == "lead" then
            local nums = {}
            for n in string.gmatch(rest, "%d+") do nums[#nums + 1] = tonumber(n) end
            if #nums == 0 then Say("사용법: /wcal alert lead 60 10  (시작 N분 전에 알림)"); return end
            table.sort(nums)
            DB.settings.lead = nums
            Say("시작 전 알림: " .. table.concat(nums, "분, ") .. "분 전")
        else
            DB.settings.alertsOff = not DB.settings.alertsOff
            Say(DB.settings.alertsOff and "알림 끔" or "알림 켬")
        end
        UpdateAlertButton()
        pcall(CheckReminders)
        return
    end
    if cmd == "preset" or cmd == "프리셋" then
        if DB then PR.OpenManager() end
        return
    end
    if cmd == "merge" then
        if not DB then return end
        DB.settings.mergeByTitle = not DB.settings.mergeByTitle
        Say(DB.settings.mergeByTitle and "제목·시간이 같은 일정을 하나로 합쳐서 봐요 (예전 방식)" or "일정 ID로 구분해서 따로 봐요 (기본)")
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
        if not DB or not v or v < 0.6 or v > 2 then Say("사용법: /wcal scale 1.2  (0.6 ~ 2.0)"); return end
        DB.settings.scale = v; ApplyScale(); S.Refresh(); Say("배율 " .. v)
        return
    end
    if cmd == "minimap" then
        if not DB then return end
        DB.settings.mmHide = not DB.settings.mmHide
        PlaceMinimapButton()
        Say(DB.settings.mmHide and "미니맵 버튼 숨김" or "미니맵 버튼 표시")
        return
    end
    if cmd == "info" then
        if not DB then return end
        for key, m in pairs(DB.info) do
            Say(string.format("%s => %s (난이도 ID %s)", key, m.label or "-", tostring(m.diffId)))
        end
        return
    end
    if cmd == "chars" then
        if not DB then return end
        for key, c in pairs(DB.chars) do
            Say(string.format("%s - 마지막 동기화 %s", key, c.updated and date("%m/%d %H:%M", c.updated) or "?"))
        end
        return
    end
    f:SetShown(not f:IsShown())
end
