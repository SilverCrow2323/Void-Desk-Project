from pathlib import Path
import re
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from desk.desktop_input import DesktopInputBridge  # noqa: E402


def _pygame_stub():
    names = (
        "RETURN", "ESCAPE", "a", "b", "x", "y", "1", "2", "3", "4", "q", "e", "F8", "F9", "m",
        "UP", "DOWN", "LEFT", "RIGHT",
    )
    values = {f"K_{name}": name.lower() for name in names}
    values.update({"joystick": None})
    return SimpleNamespace(**values)


def test_love_and_pygame_keyboard_actions_remain_identical():
    bridge = DesktopInputBridge(_pygame_stub())
    source = (ROOT / "love" / "core" / "input.lua").read_text(encoding="utf-8")
    block = source.split("input.KEYMAP = {", 1)[1].split("\n}", 1)[0]
    pairs = re.findall(r'(?:\["([^"]+)"\]|([a-z0-9]+))\s*=\s*"([^"]+)"', block)
    love_map = {(quoted or plain): action for quoted, plain, action in pairs}
    directions = {"up", "down", "left", "right"}
    love_actions = {key: value for key, value in love_map.items() if key not in directions}
    pygame_actions = {key: value.lower() for key, value in bridge.keymap.items()}
    assert love_actions == pygame_actions


def test_pygame_stub_does_not_open_or_require_a_controller():
    bridge = DesktopInputBridge(_pygame_stub())
    assert bridge.poll() == []
    assert bridge.hat() == (0, 0)


def test_escape_and_function_keys_keep_the_documented_logical_actions():
    bridge = DesktopInputBridge(_pygame_stub())
    assert bridge.keymap["escape"] == "B"
    assert bridge.keymap["f8"] == "SELECT"
    assert bridge.keymap["f9"] == "START"
    assert bridge.keymap["m"] == "MENU"
