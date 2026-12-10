-- 와우 애드온을 PC에서 돌려 보기 위한 최소 모의 환경 (Lua 5.1)
local M = {}
local env = _G

STANDARD_TEXT_FONT = "Fonts\\FRIZQT__.TTF"
date = os.date
time = os.time
tinsert = table.insert
tremove = table.remove
tContains = function(t, v) for _, x in ipairs(t) do if x == v then return true end end return false end
wipe = function(t) for k in pairs(t) do t[k] = nil end return t end
strsplit = function(sep, str)
    local out = {}
    for piece in string.gmatch(str, "([^" .. sep .. "]+)") do out[#out + 1] = piece end
    return unpack(out)
end
strtrim = function(s2) return (string.gsub(s2 or "", "^%s*(.-)%s*$", "%1")) end
strupper, strlower, strfind, strsub, strformat = string.upper, string.lower, string.find, string.sub, string.format
format = string.format
max, min, floor, abs = math.max, math.min, math.floor, math.abs
UIParent = nil
UISpecialFrames = {}
SOUNDKIT = { IG_MAINMENU_OPEN = 1, IG_QUEST_LIST_SELECT = 2, RAID_WARNING = 3 }
RAID_CLASS_COLORS = {}
LOCALIZED_CLASS_NAMES_MALE = {}
for _, c in ipairs({ "WARRIOR","PALADIN","HUNTER","ROGUE","PRIEST","DEATHKNIGHT","SHAMAN",
                     "MAGE","WARLOCK","MONK","DRUID","DEMONHUNTER","EVOKER" }) do
    RAID_CLASS_COLORS[c] = { r = 0.6, g = 0.4, b = 0.8 }
    LOCALIZED_CLASS_NAMES_MALE[c] = c
end

-- 가짜 시계: C_Timer.After 의 '초' 를 지켜야 애드온의 순서 의존 코드가 실제처럼 돕니다
local timers, vnow = {}, 0
C_Timer = {
    After = function(sec, fn) timers[#timers + 1] = { at = vnow + (tonumber(sec) or 0), fn = fn } end,
    NewTicker = function(sec, fn) return { Cancel = function() end } end,
}
function M.Now() return vnow end
-- 가상 시간을 step 초씩 rounds 번 흘려보냄
function M.RunTimers(rounds, step)
    step = step or 0.5
    for _ = 1, (rounds or 3) do
        vnow = vnow + step
        local due, rest = {}, {}
        for _, t in ipairs(timers) do
            if t.at <= vnow then due[#due + 1] = t else rest[#rest + 1] = t end
        end
        timers = rest
        table.sort(due, function(a, b) return a.at < b.at end)
        for _, t in ipairs(due) do
            local ok, err = pcall(t.fn)
            if not ok then M.errors[#M.errors + 1] = tostring(err) end
        end
    end
end

function GetTime() return M.Now() end
function GetServerTime() return os.time() end
function UnitName() return "테스트" end
function GetRealmName() return "아즈샤라" end
function GetNormalizedRealmName() return "아즈샤라" end
function UnitClass() return "전사", "WARRIOR" end
function PlaySound() end
function PlaySoundFile() end
function InCombatLockdown() return false end
function IsInGroup() return false end
function IsInRaid() return false end
function GetNumGroupMembers() return 0 end
function UnitInRaid() return nil end
function UnitInParty() return false end
function UnitIsGroupLeader() return false end
function UnitIsGroupAssistant() return false end
function GetAddOnMetadata() return "1.0" end
function GetBuildInfo() return "12.0.7", "60000", nil, 120007 end
StaticPopupDialogs = {}
function GetLocale() return M.locale or "koKR" end
function ReloadUI() M.reloaded = true end
SlashCmdList = {}
SLASH_WARBANDCAL1 = nil
function StaticPopup_Show(which, a, b) M.popups[#M.popups + 1] = { which = which, a = a, b = b }; return { data = nil } end
function StaticPopup_Hide() end
function ToggleCalendar() M.calendarToggled = true end
function CloseDropDownMenus() end
function ChatFrame_AddMessage() end
function GameTooltip_SetTitle() end
Minimap = nil  -- 아래에서 프레임으로 대체

local printed = {}
local realprint = print
function print(...)
    local t = {}
    for i = 1, select("#", ...) do t[#t + 1] = tostring((select(i, ...))) end
    printed[#printed + 1] = table.concat(t, " ")
end
M.printed = printed

---------------------------------------------------------------------
-- 프레임 모의: 쓰지 않는 메서드는 전부 자기 자신을 돌려주는 빈 함수
---------------------------------------------------------------------
local Frame = {}
-- 애드온이 부르는 위젯 메서드는 '동사' 로 시작합니다. 그 외의 이름(Inset, TitleText, ev ...)은
-- 실제 와우처럼 nil 을 돌려줘야 하므로 접두어로 구분합니다.
local VERBS = { "Set", "Get", "Is", "Can", "Has", "Register", "Unregister", "Create", "Clear",
                "Start", "Stop", "Enable", "Disable", "Add", "Show", "Hide", "Toggle", "Lock",
                "Unlock", "Play", "Update", "Raise", "Lower", "Select", "Insert", "Hook", "Draw",
                "Apply", "Reset", "Scroll", "Highlight", "Do", "Request", "Open", "Close", "Click" }
local function isMethod(k)
    if type(k) ~= "string" then return false end
    for _, v in ipairs(VERBS) do
        if string.sub(k, 1, #v) == v then return true end
    end
    return false
end
Frame.__index = function(tbl, k)
    local v = rawget(Frame, k)
    if v ~= nil then return v end
    if not isMethod(k) then return nil end
    local fn = function(self, ...) return self end
    rawset(tbl, k, fn)
    return fn
end

local allFrames = {}
local function newFrame(kind, name, parent, template)
    local fr = setmetatable({ _kind = kind, _name = name, _parent = parent, _template = template,
                              _shown = true, _scripts = {}, _text = "", _children = {}, _w = 100, _h = 20 }, Frame)
    allFrames[#allFrames + 1] = fr
    if name then env[name] = fr end
    if parent and parent._children then parent._children[#parent._children + 1] = fr end
    return fr
end

function Frame:SetScript(k, fn) self._scripts[k] = fn end
function Frame:GetScript(k) return self._scripts[k] end
function Frame:HookScript(k, fn) self._scripts[k] = fn end
function Frame:Show() self._shown = true; if self._scripts.OnShow then self._scripts.OnShow(self) end end
function Frame:Hide()
    local was = self._shown
    self._shown = false
    if was and self._scripts.OnHide then self._scripts.OnHide(self) end
end
function Frame:SetShown(b) if b then self:Show() else self:Hide() end end
function Frame:IsShown() return self._shown and true or false end
function Frame:IsVisible() return self:IsShown() end
function Frame:SetText(t) self._text = t == nil and "" or tostring(t) end
function Frame:GetText() return self._text end
function Frame:SetSize(w, h) self._w, self._h = w, h; self._wset, self._hset = true, true end
function Frame:GetWidth() return self._w end
function Frame:GetHeight() return self._h end
function Frame:SetHeight(h) self._h = h; self._hset = true end
function Frame:SetWidth(w) self._w = w; self._wset = true end
function Frame:GetStringHeight()
    local t = string.gsub(string.gsub(self._text or "", "|c%x%x%x%x%x%x%x%x", ""), "|r", "")
    local size = self._fsize or 12
    local n = 0
    for _ in string.gmatch(t, "[%z\1-\127\194-\244][\128-\191]*") do n = n + 1 end
    if not self._wset or self._wrap == false then return size + 2 end
    local lines = math.max(1, math.ceil(n * size * 0.85 / math.max(1, self._w)))
    return lines * (size + 2)
end
function Frame:GetStringWidth() return 80 end
function Frame:CreateTexture() return newFrame("Texture", nil, self) end
function Frame:CreateFontString() return newFrame("FontString", nil, self) end
function Frame:GetFontString() self._fs = self._fs or newFrame("FontString", nil, self); return self._fs end
function Frame:GetNormalTexture() return newFrame("Texture", nil, self) end
function Frame:GetHighlightTexture() return newFrame("Texture", nil, self) end
function Frame:GetPushedTexture() return newFrame("Texture", nil, self) end
function Frame:GetNumber() return tonumber(self._text) or 0 end
function Frame:GetParent() return self._parent end
function Frame:GetObjectType() return self._kind end
function Frame:GetName() return self._name end
function Frame:GetEffectiveScale() return 1 end
function Frame:GetScale() return 1 end
function Frame:GetLeft() return 0 end
function Frame:GetTop() return 600 end
function Frame:GetRight() return 800 end
function Frame:GetBottom() return 0 end
function Frame:GetCenter() return 400, 300 end
function Frame:GetValue() return self._value or 0 end
function Frame:SetValue(v) self._value = v; if self._scripts.OnValueChanged then self._scripts.OnValueChanged(self, v) end end
function Frame:RegisterEvent(e) self._events = self._events or {}; self._events[e] = true end
function Frame:UnregisterEvent(e) if self._events then self._events[e] = nil end end
function Frame:IsEventRegistered(e) return self._events and self._events[e] or false end
function Frame:GetChildren() return unpack(self._children) end
function Frame:GetRegions() return unpack(self._children) end
function Frame:GetNumPoints() return 1 end
function Frame:GetPoint() return "TOPLEFT", self._parent, "TOPLEFT", 0, 0 end
function Frame:Click() if self._scripts.OnClick then self._scripts.OnClick(self, "LeftButton") end end


-- 화면 미리보기용 기록 (SetPoint / 색 / 글꼴)
function Frame:SetPoint(point, rel, relPoint, x, y)
    self._points = self._points or {}
    if type(rel) == "number" then rel, relPoint, x, y = nil, point, rel, relPoint end
    if type(rel) == "string" then rel = _G[rel] end
    if rel == nil and type(relPoint) == "number" then x, y, relPoint = relPoint, x, nil end
    self._points[#self._points + 1] = { point = point, rel = rel or self._parent, relPoint = relPoint or point, x = x or 0, y = y or 0 }
end
function Frame:ClearAllPoints() self._points = {} ; self._all = nil end
function Frame:SetAllPoints(rel) self._all = rel or self._parent end
function Frame:SetColorTexture(r, g, b, a) self._color = { r, g, b, a or 1 } end
function Frame:SetVertexColor(r, g, b, a) self._vcolor = { r, g, b, a or 1 } end
function Frame:SetFont(path, size, flags) self._fsize = size; return true end
function Frame:SetTextColor(r, g, b) self._tcolor = { r, g, b } end
function Frame:SetJustifyH(j) self._justify = j end
function Frame:SetWordWrap(w) self._wrap = w end
function Frame:SetVerticalScroll(v) self._vscroll = v end
function Frame:GetVerticalScroll() return self._vscroll or 0 end
function Frame:SetScrollChild(c) self._scrollChild = c; c._scrollParent = self end
function Frame:SetFrameStrata(st) self._strata = st end
function Frame:SetTexture(t) self._tex = t end

function CreateFrame(kind, name, parent, template) return newFrame(kind, name, parent, template) end
UIParent = newFrame("Frame", "UIParent", nil)
Minimap = newFrame("Frame", "Minimap", UIParent)
GameTooltip = newFrame("GameTooltip", "GameTooltip", UIParent)
M.tooltipLines = {}
function GameTooltip:SetOwner() M.tooltipLines = {}; return self end
function GameTooltip:AddLine(t) M.tooltipLines[#M.tooltipLines + 1] = t; return self end
M.frames = allFrames
M.errors = {}
M.popups = {}

-- 이벤트 보내기
function M.Fire(event, ...)
    for _, fr in ipairs(allFrames) do
        if fr._events and fr._events[event] and fr._scripts.OnEvent then
            local ok, err = pcall(fr._scripts.OnEvent, fr, event, ...)
            if not ok then M.errors[#M.errors + 1] = event .. ": " .. tostring(err) end
        end
    end
end

---------------------------------------------------------------------
-- 달력 API 모의
---------------------------------------------------------------------
local _now = os.date('*t')
local CAL = { days = {}, textures = {}, invites = {}, open = nil, month = _now.month, year = _now.year }
M.CAL = CAL

-- WBC_REALM_SHIFT: realm clock minus this PC's clock in hours (e.g. -17 for a US West realm seen from Korea)
-- WBC_REALM_UTC: the realm's UTC offset in hours (default 9 = Korea)
local REALM_SHIFT = (tonumber(os.getenv("WBC_REALM_SHIFT") or "0") or 0) * 3600
local REALM_UTC = (tonumber(os.getenv("WBC_REALM_UTC") or "9") or 9) * 3600
C_DateAndTime = {
    GetServerTimeLocal = function() return os.time() + REALM_UTC end,
    GetCurrentCalendarTime = function()
        local t = os.date("*t", os.time() + REALM_SHIFT)
        return { year = t.year, month = t.month, monthDay = t.day, hour = t.hour, minute = t.min, weekday = t.wday }
    end,
    GetCurrentCalendarTimeDateOnly = function()
        local t = os.date("*t")
        return { year = t.year, month = t.month, monthDay = t.day }
    end,
}

local function monthKey(y, m) return string.format("%04d-%02d", y, m) end

C_Calendar = {}
function C_Calendar.OpenCalendar() CAL.opened = true end
function C_Calendar.SetAbsMonth(m, y) CAL.month, CAL.year = m, y end
function C_Calendar.GetMonthInfo(offset)
    local m, y = CAL.month, CAL.year
    if offset and offset ~= 0 then
        m = m + offset
        while m > 12 do m, y = m - 12, y + 1 end
        while m < 1 do m, y = m + 12, y - 1 end
    end
    local days = os.date("*t", os.time({ year = y, month = m + 1, day = 0, hour = 12 })).day
    local first = os.date("*t", os.time({ year = y, month = m, day = 1, hour = 12 })).wday
    return { month = m, year = y, numDays = days, firstWeekday = first, numDaysInMonth = days }
end
local function dayList(offset, day)
    local mi = C_Calendar.GetMonthInfo(offset)
    return CAL.days[monthKey(mi.year, mi.month)] and CAL.days[monthKey(mi.year, mi.month)][day] or {}
end
function C_Calendar.GetNumDayEvents(offset, day) return #dayList(offset, day) end
function C_Calendar.GetDayEvent(offset, day, i)
    local e = dayList(offset, day)[i]
    if not e then return nil end
    local mi = C_Calendar.GetMonthInfo(offset)
    return {
        title = e.title, eventID = e.id, eventType = e.etype or 0,
        calendarType = e.ctype or "PLAYER", inviteStatus = e.status or 1,
        startTime = { year = mi.year, month = mi.month, monthDay = day, hour = e.hour, minute = e.minute },
        isLocked = e.locked, modStatus = e.mod, sequenceType = e.seq or "", difficultyName = e.diffName,
    }
end
function C_Calendar.OpenEvent(offset, day, i)
    local e = dayList(offset, day)[i]
    CAL.open = e
    CAL.openPos = { offset = offset, day = day, index = i }
    -- 실제 게임처럼 조금 뒤에 CALENDAR_OPEN_EVENT 가 옵니다
    C_Timer.After(0.1, function() M.Fire("CALENDAR_OPEN_EVENT") end)
    C_Timer.After(0.2, function() M.Fire("CALENDAR_UPDATE_INVITE_LIST") end)
    return e ~= nil
end
function C_Calendar.CloseEvent() CAL.open = nil end
function C_Calendar.GetEventInfo()
    local e = CAL.open
    if not e then return nil end
    local mi = C_Calendar.GetMonthInfo(CAL.openPos.offset)
    return {
        title = e.title, description = e.desc or "", creator = e.creator or "공대장-아즈샤라",
        eventType = e.etype or 0, textureIndex = e.texIndex, isLocked = e.locked,
        time = { year = mi.year, month = mi.month, monthDay = CAL.openPos.day, hour = e.hour, minute = e.minute },
        calendarType = e.ctype or "PLAYER", sequenceType = e.seq, inviteStatus = e.status or 1,
    }
end
function C_Calendar.GetNumInvites() return CAL.open and #(CAL.open.invites or {}) or 0 end
function C_Calendar.EventGetInvite(i)
    local inv = CAL.open and (CAL.open.invites or {})[i]
    if not inv then return nil end
    return { name = inv.name, classFilename = inv.class, inviteStatus = inv.status, modStatus = inv.mod }
end
function C_Calendar.EventGetTextures(etype) return CAL.textures[etype] or {} end
function C_Calendar.IsActionPending() return false end
function C_Calendar.CanSendInvite() return true end
function C_Calendar.EventSetLocked() CAL.open.locked = true; CAL.setLocked = true end
function C_Calendar.EventClearLocked() CAL.open.locked = nil; CAL.setLocked = false end
function C_Calendar.UpdateEvent() CAL.updated = (CAL.updated or 0) + 1 end
function C_Calendar.CreatePlayerEvent() CAL.creating = {} end
function C_Calendar.EventSetTitle(t) CAL.creating.title = t end
function C_Calendar.EventSetDescription(t) if CAL.creating then CAL.creating.desc = t elseif CAL.open then CAL.open.desc = t end end
function C_Calendar.EventSetDate(m, d, y) CAL.creating.m, CAL.creating.d, CAL.creating.y = m, d, y end
function C_Calendar.EventSetTime(h, mi) CAL.creating.hour, CAL.creating.minute = h, mi end
function C_Calendar.EventSetType(t) CAL.creating.etype = t end
function C_Calendar.EventSetTextureID(i) CAL.creating.texIndex = i end
function C_Calendar.AddEvent() CAL.added = (CAL.added or 0) + 1 end
function C_Calendar.EventInvite(name) CAL.invited = CAL.invited or {}; table.insert(CAL.invited, name) end
function C_Calendar.SetAbsMonth2() end
function C_Calendar.ContextMenuEventRemove() CAL.removed = (CAL.removed or 0) + 1; CAL.deleted = (CAL.deleted or 0) + 1 end
function C_Calendar.RemoveEvent() CAL.removed = (CAL.removed or 0) + 1; CAL.left = (CAL.left or 0) + 1 end
function C_Calendar.ContextMenuEventCanRemove() return CAL.canRemove ~= false end
function C_Calendar.ContextMenuSelectEvent() end
function C_Calendar.ContextMenuEventCopy() CAL.copied = (CAL.copied or 0) + 1 end
function C_Calendar.ContextMenuEventPaste() CAL.pasted = (CAL.pasted or 0) + 1 end
function C_Calendar.EventSetStatus(s) CAL.status = s end
function C_Calendar.EventAvailable() return true end
function C_Calendar.GetNumPendingInvites() return 0 end
function C_Calendar.SetMonth() end
function C_Calendar.EventCanEdit() return CAL.canEdit ~= false end
C_Calendar.EventSignUp = function() end

function M.AddEvent(y, m, day, ev)
    local mk = monthKey(y, m)
    CAL.days[mk] = CAL.days[mk] or {}
    CAL.days[mk][day] = CAL.days[mk][day] or {}
    table.insert(CAL.days[mk][day], ev)
    return ev
end

function GetCurrentRegion() return tonumber(os.getenv("WBC_REGION") or "1") end
return M
