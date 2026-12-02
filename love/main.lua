local sm         = require("core.scene_manager")
local bridge     = require("core.bridge")
local config     = require("core.config")
local theme      = require("theme.loader")
local input      = require("core.input")
local inputdbg   = require("core.input_debug")
local notifications = require("core.notifications")
local crt        = require("core.crt_shader")
local visual_capture = require("core.visual_capture")
local qwasar_profile = require("core.qwasar_profile")
local qwasar_nodes = require("core.nodes")
local crt_on     = true

function love.load()
    config.load()
    theme.apply(config.get("theme", "cyberpunk"))
    local composition, profile_err = qwasar_profile.load()
    if composition then
        qwasar_nodes.apply_profile(composition)
        print("[QWASAR] profile loaded: " ..
            tostring((composition.profile or {}).name or "unnamed"))
    else
        print("[QWASAR] profile snapshot unavailable; using built-in NEXUS defaults: " ..
            tostring(profile_err or "not generated"))
    end
    bridge.init()
    crt.init()

    -- joystick discovery (log only if VOIDDESK_DEBUG_INPUT=1)
    if os.getenv("VOIDDESK_DEBUG_INPUT") == "1" then
        inputdbg.dump_joysticks()
    end

    sm.register("bootanim",  require("scenes.bootanim"))
    sm.register("intro",     require("scenes.intro"))
    sm.register("nexus",     require("scenes.nexus"))
    sm.register("hub_forge", require("scenes.hub_forge"))
    sm.register("hub_apt", require("scenes.hub_apt"))
    sm.register("hub_stub",  require("scenes.hub_stub"))
    sm.register("hub_session", require("scenes.hub_session"))
    sm.register("hub_uplink", require("scenes.hub_uplink"))
    sm.register("hub_tailscale", require("scenes.hub_tailscale"))
    sm.register("hub_syncthing", require("scenes.hub_syncthing"))
    sm.register("hub_media", require("scenes.hub_media"))
    sm.register("hub_workshop", require("scenes.hub_workshop"))
    sm.register("hub_settings", require("scenes.hub_settings"))
    sm.register("hub_display_fx", require("scenes.hub_display_fx"))
    sm.register("hub_info", require("scenes.hub_info"))

    if os.getenv("VOIDDESK_CAPTURE_ALL") == "1" then
        local ok, err = visual_capture.start_batch(sm)
        if not ok then error(err or "unable to start visual capture batch") end
    else
        sm.switch("intro", { duration = 2.0 })
    end
end

function love.update(dt)
    sm.update(dt)
    bridge.poll()
    notifications.update()
    visual_capture.update(dt)
end

function love.draw()
    crt.frame(love.timer.getDelta(), function()
        sm.draw()
    end)
    local chrome = require("core.chrome")
    local theme = require("theme.loader")
    notifications.draw(theme.get(), chrome.HEADER_H)
end

-- ─── KEYBOARD ──────────────────────────────────────────────
function love.keypressed(key, sc, isrepeat)
    if isrepeat then return end
    if key == "f12" then
        local ok, err = visual_capture.capture(sm.current_name())
        if not ok then
            print("[visual-capture] " .. tostring(err or "capture failed"))
        end
        return
    end
    if key == "f11" then
        love.window.setFullscreen(not love.window.getFullscreen())
        return
    end
    if key == "m" then
        notifications.toggle()
        return
    end
    if key == "c" then
        crt.set_enabled(not crt_on)
        crt_on = not crt_on
        return
    end
    if key == "escape" then
        input.press("b", "key:escape")
        return
    end
    local logical = input.KEYMAP[key]
    if logical then input.press(logical, "key:" .. key) end
end

-- ─── GAMEPAD (named buttons, reliable) ────────────────────
function love.gamepadpressed(joystick, button)
    local logical = input.GAMEPAD_NAMES[button]
    if logical then input.press(logical, "gamepad:" .. button) end
end

-- ─── JOYSTICK (raw buttons, fallback for unmapped controllers) ──
function love.joystickpressed(joystick, button)
    -- If it IS a gamepad, gamepadpressed already fired: skip to avoid double
    if joystick:isGamepad() then return end
    local logical = input.JOYBTN_FALLBACK[button]
    if logical then input.press(logical, "joybtn:" .. button)
    else
        if os.getenv("VOIDDESK_DEBUG_INPUT") == "1" then
            print("[input] unmapped joystick button: " .. tostring(button))
        end
    end
end

-- ─── HAT (d-pad on most devices) ───────────────────────────
function love.joystickhat(joystick, hat, direction)
    -- direction: "c" (center), "u","d","l","r","ru","rd","lu","ld"
    if direction == "u" then input.press("up",    "hat:u")
    elseif direction == "d" then input.press("down",  "hat:d")
    elseif direction == "l" then input.press("left",  "hat:l")
    elseif direction == "r" then input.press("right", "hat:r")
    end
    -- diagonal: fire the dominant axis only (menus don't like diagonals)
    -- ignored for now — user can navigate cleanly
end

-- ─── AXIS (analog stick as d-pad fallback) ────────────────
function love.joystickaxis(joystick, axis, value)
    local action = input.axis_direction(axis, value, joystick:getHatCount() > 0)
    if action then input.press(action, "axis:" .. tostring(axis)) end
end
