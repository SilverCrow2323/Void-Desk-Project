# Void Desk — Release Qualification

## Product boundary

Void Desk is a muOS handheld desktop shell with a Pygame reference frontend and an experimental LÖVE frontend. The Pygame path remains the release reference; LÖVE work is not promoted to feature parity by source CI. The PC Debian package and handheld muxapp are separate artifacts.

The current candidate is a v10.5.4-NEXUS engineering line. v12 remains a blueprint. BaseStation is a PC-only prototype and is not a secure paired handheld service or a release feature.

## Automated acceptance

- Python tests, shell syntax, LÖVE Lua syntax and UI contract tests pass.
- All explicit scene routes resolve to real modules; Forge labels are non-empty, trimmed and case-insensitively unique.
- Pygame/MUOS launcher keeps direct-framebuffer diagnostics and verified fallback behavior.
- muxapp archive root is exactly the expected Void-Desk application folder, with bounded extraction and required runtime libraries.
- Debian package metadata and dependencies validate.
- QWASAR profile resolver preserves protected START SESSION and END NODE recovery anchors.
- Generated screenshots/captures are reviewed separately; capture generation is not visual approval.

## H700 physical acceptance

Record exact RG35XX H hardware revision, muOS 2606.0 Andromeda build, controller GUID, TF1/TF2 layout, package SHA-256 and previous known-good package. Verify install, cold launch, framebuffer or SDL fallback, all 14 NEXUS destinations, hidden/disabled/reordered QWASAR nodes, controller mapping, external app hand-off, return-to-muOS, PortMaster, reboot, power-off and rollback.

Do not infer a 5 GB storage warning, LÖVE username prompt, runtime asset presence or input behavior from a source-only check; verify those exact UI/runtime behaviors in the candidate package.

## Release blockers

- Any black screen, framebuffer write error, broken recovery anchor or stale external-app environment.
- Unverified RG35XXSP Bluetooth/power-off claims.
- Missing manual visual review or physical H700 smoke-test record.
- muxapp/DEB artifacts not rebuilt from the final reviewed commit.
- BaseStation represented as secure/paired before its independent security gates pass.

## Target

Target artifacts: muOS muxapp and Debian DEB for the v10.5.4-NEXUS candidate. Current public release remains v10.2.0. No new tag or release is ready until G0–G4 and physical H700 qualification are complete.
