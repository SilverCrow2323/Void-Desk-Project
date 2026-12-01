# Frontend input parity

Void Desk has two desktop-capable UI frontends: the Pygame desktop bridge and the LÖVE frontend. They must translate keyboard shortcuts and controller identities into the same logical actions before scene routing.

## Keyboard action contract

| Input | Logical action |
|---|---|
| Arrow keys / D-pad | up, down, left, right |
| Enter / A | a |
| Escape / B | b |
| X / Y | x, y |
| 1 / 2 / 3 / 4 | l1, l2, r2, r1 |
| Q / E | l3, r3 |
| F8 / F9 / M | select, start, menu |

The Pygame bridge represents directional keyboard state through its hat helper; the LÖVE frontend emits directional actions directly. This difference is an adapter detail, not a difference in the logical action vocabulary.

## Controller identity safety

Start and R2 are distinct actions. The generic controller mapping must not alias start to r2. A device-specific muOS firmware quirk may report or route a physical button incorrectly; it must be handled in a device adapter after evidence, not by changing the shared logical action names.

## Host verification

- python -m pytest tests/test_frontend_input_parity.py
- luajit tests/test_love_input_map.lua

These tests verify source-level action-map parity and fallback identity. They do not prove physical button enumeration or muOS Andromeda behavior. Record those separately in the H700 release smoke-test evidence.
