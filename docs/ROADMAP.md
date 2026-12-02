# Void Desk — Release Roadmap

## Product boundary
Void Desk is a controller-first desktop/session utility for muOS handhelds, with a LÖVE frontend, Python service bridge, optional desktop package and muOS .muxapp distribution. It must remain English-first, preserve the existing THE FORGE/UPLINK presentation split, and keep device inspection read-only unless a separately reviewed operation is explicitly enabled.

## Architecture and dependencies
- LÖVE frontend: scene routing, input adapters, theme, diagnostics and UI rendering.
- Python service: filesystem, package and system integrations exposed through an allowlisted bridge.
- Packaging: .muxapp for muOS and .deb for supported Debian-family desktop targets.
- Runtime: pinned LÖVE 11.5/AArch64 payload with provenance and checksums; no implicit host library substitution.
- Related projects: Comet Desk for device/storage diagnostics and Dolphin Rt:Core for the shared LÖVE runtime lineage.

## Release phases
1. **Host integrity:** Python/Lua tests, bridge command parity, scene route resolution, archive/path budgets and deterministic package validation.
2. **Frontend parity:** keyboard/gamepad/axis contracts, English labels, theme routes, progress/error states and accessibility checks.
3. **muOS integration:** RG35XX H/H700 install, input mapping, TF1/TF2 probes, free-space warning and clean exit/relaunch.
4. **Desktop packaging:** .deb install/uninstall and supported XFCE session lifecycle.
5. **Release candidate:** checksums, release notes, rollback instructions and all required hardware evidence.

## Acceptance and release target
- CI host checks must pass, but cannot certify physical input, framebuffer, filesystem mounts or session launch.
- H700 qualification must record the exact muOS build, device revision, controller mapping, storage state, free-space behavior, theme/menu flow and recovery procedure.
- Target: next 10.5.x maintenance candidate; version remains unassigned until the H700 and Debian installation gates are complete.
