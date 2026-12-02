-- Run with: luajit tests/test_love_input_map.lua
local input = dofile("love/core/input.lua")

local expected = {
    up = "up", down = "down", left = "left", right = "right",
    ["return"] = "a", a = "a",
    escape = "b", b = "b",
    x = "x", y = "y",
    ["1"] = "l1", ["2"] = "l2", ["3"] = "r2", ["4"] = "r1",
    q = "l3", e = "r3",
    f8 = "select", f9 = "start", m = "menu",
}

for key, action in pairs(expected) do
    assert(input.KEYMAP[key] == action,
        string.format("keyboard key %q should map to %q, got %q",
            key, action, tostring(input.KEYMAP[key])))
end
for key, action in pairs(input.KEYMAP) do
    assert(expected[key] == action,
        string.format("unexpected desktop keyboard binding %q -> %q", key, action))
end

-- The physical controller vocabulary remains unchanged across both frontends.
assert(input.GAMEPAD_NAMES.dpup == "up")
assert(input.GAMEPAD_NAMES.a == "a")
assert(input.GAMEPAD_NAMES.b == "b")
assert(input.GAMEPAD_NAMES.leftshoulder == "l1")
assert(input.GAMEPAD_NAMES.rightshoulder == "r1")
assert(input.GAMEPAD_NAMES.leftstick == "l3")
assert(input.GAMEPAD_NAMES.rightstick == "r3")

assert(input.GAMEPAD_NAMES.start == "start")
assert(input.GAMEPAD_NAMES.righttrigger == "r2")
assert(input.JOYBTN_FALLBACK[9] == "start")
assert(input.JOYBTN_FALLBACK[7] == "r2")

print("LÖVE/Pygame desktop keyboard parity: OK")


-- Analog fallback emits only threshold-crossing edges and yields to a physical hat.
assert(input.axis_direction(0, 0.7, false) == "right")
assert(input.axis_direction(0, 0.8, false) == nil)
assert(input.axis_direction(0, 0.0, false) == nil)
assert(input.axis_direction(0, -0.7, false) == "left")
assert(input.axis_direction(1, -0.7, false) == "up")
assert(input.axis_direction(1, 0.7, false) == "down")
assert(input.axis_direction(0, 0.7, true) == nil)
assert(input.axis_direction(2, 0.7, false) == nil)

-- Shared debounce prevents duplicate hat/axis events while retaining quick button taps.
local now = 0
love = { timer = { getTime = function() return now end } }
input.clear()
local emitted = {}
input.on("press", function(action) table.insert(emitted, action) end)
input.press("up", "hat")
now = 0.05; input.press("up", "axis")
now = 0.13; input.press("up", "hat")
now = 0.14; input.press("a", "keyboard")
now = 0.16; input.press("a", "gamepad")
now = 0.20; input.press("a", "keyboard")
assert(table.concat(emitted, ",") == "up,up,a,a")

print("LÖVE analog-axis and debounce regression checks: OK")
