import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOVE = ROOT / "love"


def _labels(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    return re.findall(r'label\s*=\s*"([^"]+)"', source)


def test_forge_menu_has_no_duplicate_labels():
    labels = _labels(LOVE / "scenes" / "hub_forge.lua")
    duplicates = sorted({label for label in labels if labels.count(label) > 1})
    assert not duplicates, "duplicate Forge menu entries: " + ", ".join(duplicates)


def test_forge_menu_labels_are_nonempty_trimmed_and_casefold_unique():
    labels = _labels(LOVE / "scenes" / "hub_forge.lua")
    assert labels
    assert all(label and label == label.strip() for label in labels)
    folded = [label.casefold() for label in labels]
    duplicates = sorted({label for label in folded if folded.count(label) > 1})
    assert not duplicates, "case-insensitive duplicate Forge labels: " + ", ".join(duplicates)


def test_toolbox_calculator_and_clock_open_existing_scenes():
    source = (LOVE / "scenes" / "hub_toolbox.lua").read_text(encoding="utf-8")
    for scene in ("tool_calc", "tool_clock"):
        assert f'sm.push("{scene}", {{}})' in source
        assert (LOVE / "scenes" / f"{scene}.lua").is_file()

    assert "Coming soon: scientific + RPN" not in source
    assert "Coming soon: digital + analog" not in source


def test_forge_shell_opens_existing_shell_scene():
    source = (LOVE / "scenes" / "hub_forge.lua").read_text(encoding="utf-8")
    assert 'sm.push("hub_shell", {})' in source
    assert (LOVE / "scenes" / "hub_shell.lua").is_file()



def test_iptv_epg_fallback_ignores_empty_configured_list():
    core = (LOVE / "core" / "iptv.lua").read_text(encoding="utf-8")
    scene = (LOVE / "scenes" / "hub_iptv.lua").read_text(encoding="utf-8")

    assert "function iptv.select_epg_urls(cfg_urls, playlist_urls)" in core
    assert 'type(cfg_urls) == "table" and #cfg_urls > 0' in core
    assert 'type(playlist_urls) == "table" and #playlist_urls > 0' in core
    assert "cfg and cfg.epg_urls, resp and resp.epg_urls" in scene
    assert "local urls = cfg.epg_urls or resp.epg_urls" not in scene


def test_external_tools_status_widget_uses_the_same_status_publisher():
    source = (LOVE / "scenes" / "hub_external.lua").read_text(encoding="utf-8")
    assert "local function publish_status(scene, message)" in source
    assert 'widgets.info_row(20, 148, W-40, "Status", status_msg, nc, alpha)' in source
    assert 'publish_status(scene, "Loading external tools...")' in source
    assert 'publish_status(scene, "Launched: " .. t.name)' in source
    assert 'publish_status(scene, "Failed: " .. (resp.error or "unknown"))' in source
    assert 'scene.set_status("Loading external tools...")' not in source


def test_love_visual_capture_includes_diagnostics_and_monitor():
    capture = (LOVE / "core" / "visual_capture.lua").read_text(
        encoding="utf-8"
    )
    for scene in ("hub_diagnostics", "hub_monitor"):
        assert f'name = "{scene}"' in capture
        assert (LOVE / "scenes" / f"{scene}.lua").is_file()

    # The generic error/stub page is a fallback, not a user-facing feature.
    assert 'name = "hub_stub"' not in capture


def test_all_love_bridge_commands_are_registered_by_the_service():
    service = (ROOT / "service" / "voiddesk_service.py").read_text(
        encoding="utf-8"
    )
    registered = set(re.findall(
        r'^\s*"([a-z0-9_]+)"\s*:\s*h_[a-z0-9_]+,',
        service,
        re.MULTILINE,
    ))
    called = set()
    for source_path in LOVE.rglob("*.lua"):
        source = source_path.read_text(encoding="utf-8")
        called.update(re.findall(
            r'bridge\.call\(\s*["\']([a-z0-9_]+)["\']',
            source,
        ))
    missing = sorted(called - registered)
    assert not missing, "LÖVE bridge commands without service handlers: " + ", ".join(missing)



def test_media_vault_subroutes_resolve_and_use_the_registered_mainline_contract():
    home = (LOVE / "scenes" / "hub_media.lua").read_text(encoding="utf-8")
    contracts = {
        "void_radio": {
            "radio_search", "radio_favorites", "radio_favorite_toggle",
            "radio_play", "radio_action", "radio_status",
        },
        "media_library": {"media_list", "media_play", "media_stop"},
    }
    legacy = {
        "radio_list", "radio_toggle_favorite", "radio_stop",
        "media_roots", "media_play_file", "media_playback_status",
    }
    for scene_name, expected in contracts.items():
        assert f'sm.push("{scene_name}", {{}})' in home
        scene_path = LOVE / "scenes" / f"{scene_name}.lua"
        assert scene_path.is_file(), f"MEDIA VAULT route has no scene: {scene_name}"
        source = scene_path.read_text(encoding="utf-8")
        for command in expected:
            assert f'bridge.call("{command}"' in source, (
                f"{scene_name} is missing mainline bridge call {command}"
            )
        for command in legacy:
            assert f'bridge.call("{command}"' not in source, (
                f"{scene_name} uses obsolete bridge API name {command}"
            )


def test_all_explicit_hub_scene_pushes_resolve_to_real_scenes():
    missing = set()
    for source_path in (LOVE / "scenes").glob("hub_*.lua"):
        source = source_path.read_text(encoding="utf-8")
        for scene_name in re.findall(
            r'sm\.push\(\s*["\']([a-zA-Z0-9_]+)["\']',
            source,
        ):
            if not (LOVE / "scenes" / f"{scene_name}.lua").is_file():
                missing.add(f"{source_path.name} -> {scene_name}")
    assert not missing, "hub routes without scene modules: " + ", ".join(sorted(missing))


def test_visible_media_vault_destinations_are_not_replaced_by_stub_routes():
    home = (LOVE / "scenes" / "hub_media.lua").read_text(encoding="utf-8")
    for destination in ("void_radio", "media_library", "hub_iptv"):
        assert f'sm.push("{destination}", {{}})' in home
        assert (LOVE / "scenes" / f"{destination}.lua").is_file()
    assert 'sm.push("hub_stub", {})' not in home



def test_primary_hub_modules_exist_in_both_frontends():
    root = Path(__file__).resolve().parents[1]
    love_scenes = root / "love" / "scenes"
    pygame_hubs = root / "desk" / "hubs"
    shared_hubs = {
        "forge": "hub_forge.lua",
        "info": "hub_info.lua",
        "mapps": "hub_mapps.lua",
        "media": "hub_media.lua",
        "settings": "hub_settings.lua",
        "toolbox": "hub_toolbox.lua",
        "uplink": "hub_uplink.lua",
        "workshop": "hub_workshop.lua",
    }
    missing = []
    for hub, love_scene in shared_hubs.items():
        if not (pygame_hubs / f"{hub}.py").is_file():
            missing.append(f"Pygame:{hub}")
        if not (love_scenes / love_scene).is_file():
            missing.append(f"LÖVE:{love_scene}")
    assert not missing, "primary frontend modules missing: " + ", ".join(missing)
