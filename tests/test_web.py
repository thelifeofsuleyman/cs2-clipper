import re
import shutil
import subprocess
from pathlib import Path

import pytest


def _gsi(kills):
    return {"player": {"match_stats": {"kills": kills}, "team": "T"},
            "map": {"name": "de_mirage", "round": 3}}


def test_first_run_redirects_to_setup(app_client):
    client, cfg, *_ = app_client
    r = client.get("/", follow_redirects=False)
    assert r.status_code == 302 and "/setup" in r.headers["Location"]


def test_dashboard_after_setup(app_client):
    client, cfg, *_ = app_client
    cfg.set("first_run", False)
    r = client.get("/")
    assert r.status_code == 200 and b"clipGrid" in r.data


def test_setup_page_renders(app_client):
    client, cfg, *_ = app_client
    r = client.get("/setup")
    assert r.status_code == 200 and b"rec_preset" in r.data
    assert b'data-first-run=true' in r.data
    assert b'id=settingsIntro hidden' in r.data
    cfg.set("first_run", False)
    regular = client.get("/setup")
    assert b'data-first-run=false' in regular.data
    assert b'id=setupIntro hidden' in regular.data


def test_settings_navigation_follows_a_clear_setup_order(app_client):
    client, *_ = app_client
    html = client.get("/setup").get_data(as_text=True)
    nav = html.split('<nav class=settings-nav', 1)[1].split('</nav>', 1)[0]
    sections = re.findall(r'href="#([a-z-]+)">([^<]+)</a>', nav)
    assert sections == [
        ("connection", "Connect CS2"),
        ("recording", "Recording"),
        ("highlights", "Highlights"),
        ("storage", "Storage"),
        ("sharing", "Sharing"),
        ("capture-test", "Test recording"),
    ]
    panels = re.findall(r'<section class=step id=([a-z-]+) data-settings-panel hidden>', html)
    assert set(panels) == {section for section, _ in sections}
    section_html = {
        section: html.split(f'<section class=step id={section} ', 1)[1].split('</section>', 1)[0]
        for section in panels
    }
    section_controls = {
        "connection": "connectBtn",
        "recording": "enableReplayHotkey",
        "highlights": "highlight_modes",
        "storage": "clips_dir",
        "sharing": "tg_en",
        "capture-test": "previewBtn",
    }
    for section, control in section_controls.items():
        assert f'<h2>' in section_html[section]
        assert f'id={control}' in section_html[section]
    assert "links.map(link => document.querySelector(link.hash + '[data-settings-panel]'))" in html
    assert '<button class=ghost id=moreSetupSettings type=button aria-expanded=false aria-controls="settingsNav settingsSearch" hidden>More settings</button>' in html
    assert "let advancedSetupVisible = false;" in html
    assert "const guided = firstRun && !advancedSetupVisible;" in html
    assert "$('.settings-search').hidden = guided;" in html
    assert "if (options.some(option => option.value === currentSection)) settingsSection.value = currentSection;" in html
    assert "$('#moreSetupSettings').setAttribute('aria-expanded', String(advancedSetupVisible));" in html
    assert "history.replaceState(null, '', '#' + lastGuidedSetupSection);" in html
    assert "if (firstRun && ['storage', 'sharing'].includes(section) && !advancedSetupVisible)" in html
    assert "$('#enableReplayHotkey').checked = Boolean($('#replay_hotkey').value);" in html
    assert "hotkeys:{replay:$('#enableReplayHotkey').checked ? $('#replay_hotkey').value : ''}" in html
    assert "$('#finishBtn').disabled = settingsBusy || replayShortcutMissing || (!firstRun && !dirty);" in html
    assert "$('#enableReplayHotkey').onchange = () =>" in html
    assert "Set to 2 to skip solo kills." in html
    assert "Time between kills" in html
    assert "Start a new clip after this many seconds without a kill." in html
    assert "Find clips after moving folders" in html
    assert "Choose the old folder and the folder where the videos are now." in html
    assert "relinks clips when their filenames and subfolders match." in html
    assert ".row input[type=checkbox]:checked:disabled" in html
    assert "$('#connectBtn').hidden = connectionReady();" in html
    assert "$('#finishBtn').hidden = !finalStep || !connectionReady();" in html
    assert "Launch CS2 to start sending game updates to RoundLatch." in html
    assert "Connect CS2 to install the game update file." in html
    assert 'id=setupIntro hidden' not in html
    assert '<section class=project-card aria-labelledby=projectTitle>' in html
    assert 'About RoundLatch' in html and 'Clips stay on this computer unless you choose a sharing destination in Settings.' in html
    assert 'Report a problem or suggest an idea' in html
    assert "Choose a custom CS2 cfg folder to set up the connection." in html
    assert "$('#backToLibrary').textContent = 'Back to ' + returnTitles[returnTab]" in html
    assert "$('#returnAfterReconnect').textContent = $('#backToLibrary').textContent.replace(/^Back/, 'Return')" in html
    assert "@media(max-width:720px)" in html and ".settings-section-picker{display:block}" in html
    assert 'video id=testVideo controls playsinline aria-label="Test recording playback" hidden' in html
    assert 'id=checkReplay disabled' in html
    assert 'id=captureBtn disabled' in html
    assert 'id=previewBtn disabled' in html
    assert "const canRunTests = Boolean(d.ffmpeg);" in html
    assert "['checkReplay', 'captureBtn', 'previewBtn'].includes(target.id) && target.disabled" in html
    assert "if (!$('#ffmpegNotice').hidden)" in html
    assert "Recording tests need FFmpeg. Check the status above before trying again." in html
    assert "target = $('#ffmpegNotice');" in html
    assert "This recording test is already running. Check its status below." in html
    assert "target = $('#testOut');" in html
    assert "$('#' + id).disabled = !canRunTests" in html


def test_install_site_matches_first_run_connection_flow():
    html = (Path(__file__).resolve().parents[1] / "site" / "index.html").read_text(encoding="utf-8")
    assert "First-time setup starts with" in html
    assert "The final Start button appears after the guided steps." in html
    assert "CS2 connection</strong>" not in html
    assert "Make a test clip" in html and "check the picture and sound" in html
    assert 'aria-label="RoundLatch library preview"' in html
    assert all(section in html for section in ("Clip library", "Matches", "Collections", "Favorites", "Activity", "Settings"))
    assert "2 sample clips" in html
    assert "3 clips · 24 MB" not in html
    assert "Replay controls appear when capture is ready." in html
    assert "library-preview.png" not in html
    assert 'class="trust-note"' in html
    assert "Clips stay on your PC" in html and "Sharing is optional" in html
    assert "Before you install" in html
    assert "unknown-publisher warning" in html and "SHA-256 checksum" in html
    assert "See how Windows builds are made" in html and "Check the release files" in html
    assert "Download installer" in html and "Portable ZIP" in html
    assert "Which download should I choose?" in html
    assert "https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest/download/RoundLatch-Setup.exe" in html
    assert "https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest/download/RoundLatch-portable.zip" in html
    assert 'href="https://github.com/thelifeofsuleyman/cs2-clipper/deployments">Website deployment' in html
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    preview = Path(__file__).resolve().parents[1] / "docs" / "images" / "roundlatch-library-preview.png"
    assert preview.is_file()
    assert "![RoundLatch clip library preview](docs/images/roundlatch-library-preview.png)" in readme
    assert "does not independently verify the file's origin or integrity" in readme
    assert "automatic sharing is a separate setting" in readme
    assert "<summary>More recording, storage, audio, and sharing controls</summary>" in readme
    release_workflow = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "sha256sum RoundLatch-Setup.exe RoundLatch-portable.zip > SHA256SUMS.txt" in release_workflow
    assert "Keep only the newest version tag" in release_workflow
    assert 'repos/$GH_REPO/git/refs/tags/$tag' in release_workflow
    pages_workflow = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "Summarize the live website" in pages_workflow
    assert "## RoundLatch website is live" in pages_workflow
    assert "Published from:" in pages_workflow and "Deployment record:" in pages_workflow
    assert "Manual update:" in pages_workflow
    assert "Keep only the live website deployment" in pages_workflow
    assert "deployments: write" in pages_workflow
    assert 'current_state" != success && "$current_state" != in_progress' in pages_workflow


def test_dashboard_tabs_have_clip_and_activity_views(app_client):
    client, cfg, *_ = app_client
    cfg.set("first_run", False)
    html = client.get("/").get_data(as_text=True)
    nav = html.split('<nav id=mainNav', 1)[1].split('</nav>', 1)[0]
    tabs = re.findall(r'data-tab=([a-z]+)', nav)
    assert tabs == ["clips", "matches", "collections", "favorites", "logs"]
    assert 'section data-panel=clips' in html and 'section data-panel=logs' in html
    assert 'video id=player controls playsinline aria-label="Clip playback"' in html
    assert '<dialog class=video-dialog id=modal aria-labelledby=playerTitle>' in html
    assert "'<button data-share aria-label=\"Share ' + title + '\">Share</button>'" in html
    assert "data-batch-select" in html and "' aria-label=\"Select ' + title" in html
    assert "share?.setAttribute('aria-label', 'Share ' + title.dataset.title)" in html
    assert "shareTargetNames = (s.enabled_targets || []).filter(name => name !== 'gallery')" in html
    assert "telegram:'Telegram', discord:'Discord', youtube:'YouTube'" in html
    assert "'Send to ' + destinationNames.join(', ')" in html
    assert "renderShareTargets();" in html
    assert "batchPick.setAttribute('aria-label', 'Select ' + title.dataset.title)" in html
    assert 'id=trashSelected' in html and 'id=emptyDeleted' in html
    assert "const libraryPage = activePage === 'clips'" in html
    assert "$('#captureArea').hidden = !libraryPage" in html
    assert "$('#capturePanel').hidden = !captureNeedsAttention" in html
    normalized_html = re.sub(r"\s+", " ", html)
    assert "s.gsi_connected ? ['Capture idle', 'Review Recording settings to start the replay buffer.']" in normalized_html
    assert "['Waiting for CS2', 'Launch CS2 to start saving highlights.']" in normalized_html
    assert "chooser.value = names.includes(current) ? current : (names[0] || '')" in html
    assert "chooser.options.length ? 'No clips in this collection yet' : 'No collections yet'" in html
    assert "Add clips to this collection from your clip library." in html
    assert 'data-create-collection>Create a collection</button>' in html
    assert "Select these results" in html and "Select this collection" in html
    assert "toggleClipSelection.textContent = show ? 'Hide checkboxes' : 'Select clips';" in html
    assert '<details class=library-refine id=libraryRefine hidden><summary>Filter &amp; sort</summary>' in html
    assert "$('#libraryRefine').hidden = $('#clipFilter').hidden && $('#clipSort').hidden;" in html
    assert ".search:focus-within{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(148,188,255,.16)}" in html
    assert ".search input:focus,.search input:focus-visible{border-color:transparent;box-shadow:none;outline:0}" in html
    assert '<p id=batchStatus role=status aria-live=polite hidden></p>' in html
    assert "working:'being prepared', queued:'waiting for a break in CS2', error:'failed'" in html
    assert "progress.length ? 'After-match exports: ' + progress.join(', ') + '.' : ''" in html
    assert "$('#batchStatus').textContent = '';" in html
    assert "$('#batchStatus').hidden = true;" in html
    assert "How RoundLatch is doing" in html and "health-releases" in html
    assert 'id=downloadCount>Not checked</strong>' in html
    assert '<input type=checkbox id=healthEnabled>' in html
    assert "Reports contain only counts and timings and stay local until you copy and share them." in html
    assert ".logbox[data-empty=true]" in html
    assert "thumb-placeholder" in html and "fallbackPreview" in html
    assert "No matches yet" in html
    assert "const accessibleLabel = [map, mode, date, count, rounds].filter(Boolean).join(', ');" in html
    assert 'id=logSearch' in html and 'aria-controls=logBox' in html
    assert 'id=setupSteps' in client.get("/setup").get_data(as_text=True)
    assert 'id=resetRefine' in html
    assert '.match-rounds{display:grid;' in html
    assert 'data-select-match>Select all clips in this match</button>' in html
    assert "'\">Merge ' + count + ' clips into one round clip</button>'" in html
    assert "<summary aria-label=\"' + escape(accessibleLabel) + '\">" in html
    assert 'class=match-map>' in html and 'class=match-total>' in html
    assert '<h3 id=collectionTitle>Organize clip</h3>' in html
    assert "Choose where this clip belongs, or add a new collection." in html
    assert "@media(max-width:720px)" in html and ".desktop[data-rail=expanded] .rail nav{display:flex;flex-wrap:wrap}" in html
    assert ".desktop[data-rail=compact]{display:block}" in html
    assert ".desktop[data-rail=compact] .rail{position:static;height:auto;flex-direction:row" in html
    assert ".desktop[data-rail=compact] .rail nav{display:flex;flex:0 0 auto" in html
    assert "@media(max-width:380px)" in html
    assert ".desktop[data-rail=compact] .rail .rail-item{flex-basis:36px;width:36px" in html
    assert "matchMedia('(max-width: 820px)')" in html


def test_dashboard_inline_javascript_parses(app_client, tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is optional outside UI validation environments")
    client, cfg, *_ = app_client
    cfg.set("first_run", False)
    for page, route in (("dashboard", "/"), ("settings", "/setup")):
        html = client.get(route).get_data(as_text=True)
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)
        assert scripts
        for index, script in enumerate(scripts):
            path = tmp_path / f"{page}-{index}.js"
            path.write_text(script, encoding="utf-8")
            checked = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
            assert checked.returncode == 0, f"{page} script {index}: {checked.stderr}"


def test_close_choice_is_a_native_modal_dialog(app_client):
    client, cfg, *_ = app_client
    cfg.set("first_run", False)
    dashboard = client.get("/").get_data(as_text=True)
    settings = client.get("/setup").get_data(as_text=True)
    for html in (dashboard, settings):
        assert '<dialog class="dialog exit-dialog" id=exitDialog aria-labelledby=exitTitle>' in html
        assert "dialog.showModal();" in html
        assert "if (dialog.open) dialog.close();" in html
        assert "aria-modal=true" not in html


def test_settings_explain_local_sharing_and_low_impact_preset(app_client):
    client, cfg, *_ = app_client
    cfg.set("first_run", False)
    setup = client.get("/setup").get_data(as_text=True)
    dashboard = client.get("/").get_data(as_text=True)
    assert "window.addEventListener('beforeunload', event =>" in setup
    assert "event.returnValue = '';" in setup
    assert "if (allowSettingsLeave || !(hasChanges() || settingsBusy)) return;" in setup
    assert "toast('Changes discarded.');" in setup
    assert "document.querySelector('[data-settings-panel]:not([hidden]) h2')" in setup
    assert "Connection details are saved in RoundLatch settings on this PC." in setup
    assert "Clips stay on this PC. Enable a destination to send clips from RoundLatch." in setup
    assert "choose the Low impact preset in Advanced capture settings." in dashboard
    assert "Turn off Prioritize game FPS to enable intros and fades." in setup


def test_api_requires_same_origin_and_dashboard_session(app_client):
    client, _, _, _ = app_client
    bare = client.application.test_client()
    assert bare.get("/api/config").status_code == 403
    assert client.get("/api/config", headers={"Host": "example.test"}).status_code == 400
    assert client.post("/api/replay", headers={"Origin": "https://example.test"}).status_code == 403
    assert client.post("/", headers={"Sec-Fetch-Site": "cross-site"}, json=_gsi(0)).status_code == 403
    assert bare.post("/", json=_gsi(0)).status_code == 200
    assert "frame-ancestors 'none'" in bare.get("/setup").headers["Content-Security-Policy"]


def test_browser_settings_cannot_change_execution_paths(app_client):
    client, cfg, _, _ = app_client
    assert client.post("/api/config", json={"ffmpeg_path": "another.exe"}).status_code == 400
    assert client.post("/api/config", json={"update": {"repo": "other/project"}}).status_code == 400
    assert cfg.get("ffmpeg_path") == ""


def test_custom_folder_and_download_original(app_client, data_dir, monkeypatch):
    from aegis.clips import Clip

    client, cfg, catalog, engine = app_client
    destination = data_dir / "saved clips"
    assert client.post("/api/config", json={"storage": {"clips_dir": "relative"}}).status_code == 400
    response = client.post("/api/config", json={"storage": {"clips_dir": str(destination)}})
    assert response.status_code == 200 and cfg.get("storage.clips_dir") == str(destination)
    old_file = data_dir / "old.mp4"
    old_file.write_bytes(b"old video")
    catalog.add(Clip(id="old", path=str(old_file), created=1))

    def save(_seconds, path, _ranges):
        assert path.parent == destination
        path.write_bytes(b"new video")
        return path

    monkeypatch.setattr(engine.recorder, "save", save)
    result = client.post("/api/replay").get_json()
    assert result["ok"]
    assert result["clip"]["id"] == result["clip_id"]
    assert result["clip"]["title"] == "Manual replay"
    assert result["clip"]["size_bytes"] == len(b"new video")
    old = client.get("/clip/old/download")
    assert old.headers["Content-Disposition"].startswith("attachment;")
    assert old.data == b"old video"
    assert client.get("/clip/" + result["clip_id"] + "/video").data == b"new video"


def test_share_copy_respects_size_limit_and_clears_scratch(app_client, data_dir, monkeypatch):
    from aegis import media
    from aegis.clips import Clip

    client, _, catalog, engine = app_client
    source = data_dir / "recording.mp4"
    source.write_bytes(b"original")
    catalog.add(Clip(id="video", path=str(source), created=1))
    url = "/api/clips/video/export"
    assert client.post(url, json={"max_mb": 0}).status_code == 400
    original = client.post(url, json={"max_mb": 10})
    assert original.headers["X-Aegis-Original"] == "1" and original.data == b"original"

    with source.open("r+b") as content:
        content.truncate(10_000_001)
    output_paths = []

    def encode(ffmpeg, video, out, max_bytes, *, pause):
        assert video == source and max_bytes == 10_000_000
        assert not pause()
        output_paths.append(out)
        out.write_bytes(b"fit video")
        return True

    monkeypatch.setattr(media, "resolve_ffmpeg", lambda _: "ffmpeg")
    monkeypatch.setattr(media, "reencode_to_fit", encode)
    monkeypatch.setattr(engine, "can_batch_export", lambda: True)
    exported = client.post(url, json={"max_mb": 10})
    assert exported.mimetype == "video/mp4" and exported.data == b"fit video"
    assert "recording-share.mp4" in exported.headers["Content-Disposition"]
    assert not output_paths[0].parent.exists()
    assert source.stat().st_size == 10_000_001
    assert client.get("/api/clips").get_json()["clips"][0]["size_bytes"] == 10_000_001


def test_trimming_creates_a_new_local_clip(app_client, data_dir, monkeypatch):
    from aegis import media
    from aegis.clips import Clip

    client, cfg, catalog, _ = app_client
    folder = data_dir / "chosen folder"
    cfg.set("storage.clips_dir", str(folder))
    source = data_dir / "existing.mp4"
    source.write_bytes(b"original")
    original = Clip(id="original", path=str(source), created=1, kills=4, title="Mirage", tags=["test"])
    catalog.add(original)
    monkeypatch.setattr(media, "resolve_ffmpeg", lambda _: "ffmpeg")
    monkeypatch.setattr(media, "make_thumbnail", lambda *args: None)
    monkeypatch.setattr(media, "probe_duration", lambda _, file: 10 if file == source else 3.25)

    def trim(_ffmpeg, video, out, start, end):
        assert video == source and (start, end) == (1.25, 4.5)
        out.write_bytes(b"trimmed")
        return True

    monkeypatch.setattr(media, "trim_clip", trim)
    url = "/api/clips/original/trim"
    assert client.post(url, json={"start": -1, "end": 3}).status_code == 400
    assert client.post(url, json={"start": 9, "end": 12}).status_code == 400
    response = client.post(url, json={"start": 1.25, "end": 4.5})
    assert response.status_code == 201
    edited = response.get_json()["clip"]
    assert edited["id"] != original.id and edited["title"] == "Mirage (trim)"
    assert edited["kills"] == 0 and edited["tags"] == ["test", "trimmed"]
    assert edited["uploads"] == {}
    assert Path(catalog.get(edited["id"]).path).parent == folder
    assert client.get("/clip/" + edited["id"] + "/video").data == b"trimmed"
    assert source.read_bytes() == b"original"


def test_config_restarts_only_the_active_recorder(app_client, monkeypatch):
    client, cfg, _, engine = app_client
    cfg.set("first_run", False)
    restarts = []
    monkeypatch.setattr(engine, "restart_recording", lambda: restarts.append(cfg.get("recording.backend")))

    client.post("/api/config", json={"obs": {"port": 4456}})
    assert restarts == []
    client.post("/api/config", json={"recording": {"backend": "obs"}})
    client.post("/api/config", json={"obs": {"port": 4457}})
    client.post("/api/config", json={"engine": {"min_kills": 2}})
    assert restarts == ["obs", "obs"]


def test_quit_endpoint_schedules_exit(app_client, monkeypatch):
    client, *_ = app_client
    scheduled = {}

    class FakeTimer:
        def __init__(self, t, fn):
            self.fn = fn
        def start(self):
            scheduled["yes"] = True   # don't actually fire -> no os._exit in tests

    monkeypatch.setattr("threading.Timer", FakeTimer)
    r = client.post("/api/quit").get_json()
    assert r["ok"] is True and scheduled.get("yes")


def test_health_and_status(app_client):
    client, *_ = app_client
    h = client.get("/health").get_json()
    assert h["ok"] is True and "recorder" in h
    s = client.get("/api/status").get_json()
    assert "capturing" in s and "enabled_targets" in s


def test_diagnostics_only_reports_allowlisted_session_metrics(app_client, monkeypatch):
    client, _, _, engine = app_client
    monkeypatch.setattr(engine.recorder, "status", lambda: {
        "backend": "builtin", "capturing": True, "encoder": "h264_nvenc",
        "method": "ddagrab-d3d11", "fps": 30, "detail": "private local path",
    })
    report = client.get("/api/diagnostics").get_json()
    assert report["capture"] == {"backend": "builtin", "encoder": "h264_nvenc",
                                 "method": "ddagrab-d3d11", "fps": 30}
    assert report["this_session"] == {"attempts": 0, "saved": 0, "last_save_ms": None}
    assert "private local path" not in str(report)


def test_diagnostics_explains_missing_updates_and_repair(app_client, monkeypatch):
    from pathlib import Path
    from aegis import web
    client, _, _, engine = app_client
    monkeypatch.setattr(web, "_find_gsi_dir", lambda _: Path("C:/cs2/cfg"))
    monkeypatch.setattr(web, "_gsi_is_current", lambda *_: True)
    monkeypatch.setattr(web, "_cs2_running", lambda: True)
    monkeypatch.setattr(engine, "status", lambda: {
        "recorder": {"backend": "builtin", "state": "ready", "capturing": True},
        "replay_available": True, "gsi_connected": False, "storage": {},
    })
    report = client.get("/api/diagnostics").get_json()
    assert [check["code"] for check in report["checks"]] == ["game_updates"]
    assert "Close CS2" in report["checks"][0]["detail"]
    monkeypatch.setattr(web, "_gsi_is_current", lambda *_: False)
    report = client.get("/api/diagnostics").get_json()
    assert report["checks"][0]["code"] == "connection_file"
    assert report["checks"][0]["action"] == "Repair connection"
    monkeypatch.setattr(web, "_gsi_is_current", lambda *_: True)
    monkeypatch.setattr(engine, "status", lambda: {
        "recorder": {"backend": "builtin", "state": "ready", "capturing": True},
        "replay_available": True, "gsi_connected": True, "storage": {},
    })
    assert client.get("/api/diagnostics").get_json()["checks"] == []
    monkeypatch.setattr(web, "_gsi_is_current", lambda *_: False)
    # A live connection proves game updates work even if the file scan fails.
    assert client.get("/api/diagnostics").get_json()["checks"] == []
    monkeypatch.setattr(engine, "status", lambda: {
        "recorder": {"backend": "builtin", "state": "ready", "capturing": True,
                     "audio_source": "desktop", "audio": "capturing",
                     "audio_warning": "No audio detected yet."},
        "replay_available": True, "gsi_connected": True, "storage": {},
    })
    checks = client.get("/api/diagnostics").get_json()["checks"]
    assert [check["code"] for check in checks] == ["audio_signal"]


def test_diagnostics_identifies_capture_audio_and_storage_problems(app_client, monkeypatch):
    from aegis import web
    client, _, _, engine = app_client
    monkeypatch.setattr(web, "_find_gsi_dir", lambda _: None)
    monkeypatch.setattr(web, "_cs2_running", lambda: False)
    monkeypatch.setattr(engine, "status", lambda: {
        "recorder": {"backend": "builtin", "state": "error", "detail": "private path",
                     "audio_source": "desktop", "audio": "unavailable", "save_error": "failed"},
        "replay_available": False, "gsi_connected": False,
        "storage": {"clips": {"low": True, "available": True}},
    })
    report = client.get("/api/diagnostics").get_json()
    assert {check["code"] for check in report["checks"]} == {
        "connection_file", "capture", "save", "audio", "storage_space"}
    assert "private path" not in str(report)


@pytest.mark.parametrize("save_error,expected", [
    ("The replay buffer is still warming up.", ["buffer_warming"]),
    ("FFmpeg is unavailable.", ["ffmpeg"]),
    ("The save drive is full.", ["storage_full"]),
])
def test_diagnostics_gives_specific_save_recovery(save_error, expected):
    from aegis.web import _diagnostic_checks
    status = {"recorder": {"backend": "builtin", "state": "ready", "capturing": True,
                           "save_error": save_error},
              "replay_available": True, "gsi_connected": True,
              "storage": {"clips": {"low": True, "available": True}}}
    codes = [check["code"] for check in _diagnostic_checks(status, True, True, True)]
    assert codes == expected + ([] if save_error.endswith("full.") else ["storage_space"])


def test_diagnostics_does_not_repeat_missing_ffmpeg():
    from aegis.web import _diagnostic_checks
    status = {"recorder": {"backend": "builtin", "state": "error",
                           "detail": "FFmpeg not found at a private path",
                           "save_error": "FFmpeg is unavailable."},
              "replay_available": False, "gsi_connected": True, "storage": {}}
    checks = _diagnostic_checks(status, True, True, True)
    assert [check["code"] for check in checks] == ["ffmpeg"]
    assert "private path" not in str(checks)


def test_diagnostics_explains_obs_replay_failure_once():
    from aegis.web import _diagnostic_checks
    recorder = {"backend": "obs", "obs_connected": True, "capturing": False,
                "save_error": "Start the Replay Buffer in OBS and check its connection to RoundLatch."}
    status = {"recorder": recorder, "gsi_connected": True, "storage": {}}
    assert [check["code"] for check in _diagnostic_checks(status, True, True, True)] == ["obs_buffer"]
    recorder["capturing"] = True
    recorder["save_error"] = "OBS did not write a replay."
    assert [check["code"] for check in _diagnostic_checks(status, True, True, True)] == ["obs_save"]


def test_config_get_and_post_roundtrip(app_client):
    client, cfg, *_ = app_client
    r = client.post("/api/config", json={"recording": {"preset": "low", "clip_seconds": 20}})
    rc = r.get_json()["config"]["recording"]
    assert rc["preset"] == "low" and rc["clip_seconds"] == 20
    assert client.get("/api/config").get_json()["recording"]["preset"] == "low"


def test_detect_endpoint_shape(app_client, monkeypatch):
    from aegis import media, recorder

    def unexpected_probe(_):
        raise AssertionError("Settings detection must not start an FFmpeg process")

    monkeypatch.setattr(media, "resolve_ffmpeg", lambda _: "ffmpeg.exe")
    monkeypatch.setattr(recorder, "_encoders_text", unexpected_probe)
    client, *_ = app_client
    response = client.get("/api/detect")
    assert response.status_code == 200
    d = response.get_json()
    for key in ("cs2_cfg_dir", "ffmpeg", "encoder", "gpu_accel"):
        assert key in d


def test_gsi_ingest_updates_pending(app_client):
    client, cfg, catalog, engine = app_client
    cfg.set("engine.debounce_sec", 999)        # don't fire during the test
    client.post("/", json=_gsi(0))
    client.post("/", json=_gsi(2))
    assert engine.status()["pending_kills"] == 2


def test_clips_listing_empty(app_client):
    client, *_ = app_client
    assert client.get("/api/clips").get_json() == {"clips": []}


def test_delete_clip_removes_the_file(app_client, data_dir):
    import time
    from aegis import paths
    from aegis.clips import Clip
    client, cfg, catalog, engine = app_client
    f = paths.clips_dir() / "mirage_4K.mp4"
    f.write_bytes(b"x" * 16)
    catalog.add(Clip(id="c1", path=str(f), created=time.time(), kills=4))
    assert client.delete("/api/clips/c1").get_json()["ok"] is True
    assert not f.exists()                       # file actually deleted, not just unlisted


def test_delete_clip_keep_file(app_client, data_dir):
    import time
    from aegis import paths
    from aegis.clips import Clip
    client, cfg, catalog, engine = app_client
    f = paths.clips_dir() / "dust2_1K.mp4"
    f.write_bytes(b"x" * 16)
    catalog.add(Clip(id="c2", path=str(f), created=time.time(), kills=1))
    client.delete("/api/clips/c2?keep=1")
    assert f.exists()                           # ?keep=1 leaves the file


def test_finish_setup_requires_cs2_connection(app_client, monkeypatch, tmp_path):
    from aegis import web
    client, cfg, *_ = app_client
    assert cfg.get("first_run") is True
    assert client.post("/api/finish-setup").status_code == 409
    assert cfg.get("first_run") is True
    monkeypatch.setattr(web.config, "detect_cs2_cfg_dir", lambda: tmp_path)
    assert client.post("/api/finish-setup").status_code == 409
    assert client.post("/api/install-gsi", json={}).json["ok"]
    assert client.post("/api/finish-setup").json["ok"]
    assert cfg.get("first_run") is False


def test_finish_setup_uses_connected_cs2_integration_once(app_client, monkeypatch, tmp_path):
    from aegis import web

    client, cfg, _, engine = app_client
    cfg.set("engine.gsi_port", 3501)
    monkeypatch.setattr(web.config, "detect_cs2_cfg_dir", lambda: tmp_path)
    starts = []
    monkeypatch.setattr(engine, "restart_recording", lambda: starts.append(True))
    assert client.post("/api/install-gsi", json={}).json["restart_required"]
    first = client.post("/api/finish-setup").get_json()
    second = client.post("/api/finish-setup").get_json()
    installed = tmp_path / web._GSI_FILENAME
    assert first["ok"] and second["ok"]
    assert '"http://127.0.0.1:3501"' in installed.read_text(encoding="utf-8")
    assert client.get("/api/detect").get_json()["gsi_installed"]
    assert starts == [True]


def test_update_check_endpoint(app_client):
    client, cfg, *_ = app_client
    cfg.set("update.repo", "OWNER/REPO")        # placeholder -> no network, no update
    j = client.get("/api/update/check").get_json()
    assert j["update"] is None and "current" in j


def test_update_progress_endpoint_shape(app_client):
    client, *_ = app_client
    p = client.get("/api/update/progress").get_json()
    for key in ("state", "downloaded", "total", "pct"):
        assert key in p


def test_test_clip_endpoint_graceful_without_ffmpeg(app_client, monkeypatch):
    client, *_ = app_client
    # Force "no ffmpeg" so the endpoint reports a clean error instead of crashing.
    monkeypatch.setattr("aegis.media.resolve_ffmpeg", lambda *a, **k: None)
    j = client.post("/api/test-clip").get_json()
    assert j["ok"] is False and "ffmpeg" in j["detail"].lower()


def test_capture_test_saves_video_when_capture_method_cannot_be_saved(app_client, monkeypatch):
    client, cfg, catalog, engine = app_client
    cfg.set("recording.backend", "builtin")
    cfg.set("recording.capture", "ddagrab")
    cfg.set("first_run", False)

    def capture(_ffmpeg, output, _seconds, _cfg):
        output.write_bytes(b"test recording")
        return "gdigrab"

    def fail_update(_patch, *, persist):
        assert persist
        raise PermissionError("settings are locked")

    def unexpected_restart():
        raise AssertionError("The recorder should keep its current configuration")

    monkeypatch.setattr("aegis.media.resolve_ffmpeg", lambda *_: "ffmpeg")
    monkeypatch.setattr("aegis.media.capture_screen_test", capture)
    monkeypatch.setattr("aegis.media.stream_info", lambda *_: (5.0, False))
    monkeypatch.setattr("aegis.media.make_thumbnail", lambda *_: None)
    monkeypatch.setattr(cfg, "update", fail_update)
    monkeypatch.setattr(engine, "restart_recording", unexpected_restart)

    result = client.post("/api/capture-test").get_json()
    assert result["ok"] and result["warning"]
    assert cfg.get("recording.capture") == "ddagrab"
    assert catalog.get(result["clip_id"]).exists()
    assert client.get(f"/clip/{result['clip_id']}/video").data == b"test recording"


def test_library_poll_tracks_edits_and_external_files(app_client, data_dir, monkeypatch):
    from types import SimpleNamespace
    from aegis.clips import Clip

    client, _, catalog, _ = app_client
    clock = SimpleNamespace(now=60)
    monkeypatch.setattr("aegis.web.time", SimpleNamespace(monotonic=lambda: clock.now))
    path = data_dir / "clip.mp4"
    path.touch()
    catalog.add(Clip(id="one", path=str(path), created=1))

    def poll(revision=""):
        return client.get("/api/clips", query_string={"since": revision}).get_json()

    first = poll()
    assert not first["clips"][0]["missing"]
    assert poll(first["revision"]) == {"unchanged": True}
    clock.now += 30
    assert poll(first["revision"]) == {"unchanged": True}
    catalog.update("one", favorite=True)
    updated = poll(first["revision"])
    assert updated["clips"][0]["favorite"]
    path.unlink()
    clock.now += 30
    assert poll(updated["revision"])["clips"][0]["missing"]
    assert client.get("/api/clips").get_json()["clips"][0]["missing"]


def test_clip_audio_probe_distinguishes_silent_and_unknown(app_client, data_dir, monkeypatch):
    from aegis import media

    client, _, _, engine = app_client
    source = data_dir / "test.mp4"
    source.write_bytes(b"fixture")
    monkeypatch.setattr(media, "resolve_ffmpeg", lambda _: "ffmpeg")
    monkeypatch.setattr(media, "make_thumbnail", lambda *_: None)
    for duration, audio, expected in ((2, False, False), (2, True, True), (0, False, None)):
        monkeypatch.setattr(media, "stream_info", lambda *_: (duration, audio))
        clip = engine._catalog_clip(source, 0, "", 0, "")
        listed = next(item for item in client.get("/api/clips").json["clips"] if item["id"] == clip.id)
        assert listed["has_audio"] is expected


def test_clip_media_handles_file_disappearing_during_open(app_client, data_dir, monkeypatch):
    from aegis import paths
    from aegis.clips import Clip

    client, _, catalog, _ = app_client
    path = data_dir / "clip.mp4"
    path.write_bytes(b"video")
    thumb = paths.thumbs_dir() / "preview.jpg"
    thumb.write_bytes(b"image")
    catalog.add(Clip(id="clip", path=str(path), created=1, thumb=thumb.name))

    def disappeared(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr("aegis.web.send_file", disappeared)
    assert client.get("/clip/clip/video").status_code == 404
    assert client.get("/clip/clip/download").status_code == 404
    response = client.get("/clip/clip/thumb")
    assert response.status_code == 200 and response.mimetype == "image/png"


def test_clip_thumbnail_reuses_private_browser_cache(app_client, data_dir):
    from aegis import paths
    from aegis.clips import Clip

    client, _, catalog, _ = app_client
    url = "/clip/example/thumb"
    assert client.get(url).cache_control.no_store
    thumbnail = paths.thumbs_dir() / "example.jpg"
    thumbnail.write_bytes(b"thumbnail fixture")
    catalog.add(Clip(id="example", path=str(data_dir / "clip.mp4"), created=1, thumb=thumbnail.name))

    catalog.add(Clip(id="no-thumb", path=str(data_dir / "other.mp4"), created=2))
    clips = {clip["id"]: clip for clip in client.get("/api/clips").json["clips"]}
    assert clips["example"]["has_thumbnail"] is True
    assert clips["no-thumb"]["has_thumbnail"] is False

    response = client.get(url)
    assert response.data == b"thumbnail fixture"
    assert response.cache_control.private and response.cache_control.max_age == 300
    assert client.get(url, headers={"If-None-Match": response.headers["ETag"]}).status_code == 304


def test_clip_edit_reports_full_library_drive(app_client, data_dir, monkeypatch):
    import errno
    from aegis import paths
    from aegis.clips import Clip

    client, _, catalog, _ = app_client
    catalog.add(Clip(id="example", path=str(data_dir / "clip.mp4"), created=1, title="Original"))

    def fail(*args):
        raise OSError(errno.ENOSPC, "disk full")

    monkeypatch.setattr(paths, "atomic_write_text", fail)
    response = client.post("/api/clips/example", json={"title": "New title"})
    assert response.status_code == 507
    assert "Free some space" in response.json["error"]
    assert catalog.get("example").title == "Original"


def test_failed_settings_write_keeps_running_configuration(app_client, monkeypatch):
    import errno
    from aegis import paths

    client, cfg, _, _ = app_client
    before = cfg.as_dict()
    on_disk = paths.config_file().read_bytes()

    def fail(*args):
        raise OSError(errno.ENOSPC, "disk full")

    monkeypatch.setattr(paths, "atomic_write_text", fail)
    response = client.post("/api/config", json={"recording": {"clip_seconds": 45}})
    assert response.status_code == 507
    assert cfg.as_dict() == before
    assert paths.config_file().read_bytes() == on_disk


def test_failed_setup_finish_can_be_retried(app_client, monkeypatch, tmp_path):
    from aegis import paths, web

    client, cfg, _, engine = app_client
    monkeypatch.setattr(web.config, "detect_cs2_cfg_dir", lambda: tmp_path)
    assert client.post("/api/install-gsi", json={}).json["ok"]
    restarted = []
    monkeypatch.setattr(engine, "restart_recording", lambda: restarted.append(True))

    def fail(*args):
        raise PermissionError("settings are locked")

    with monkeypatch.context() as patch:
        patch.setattr(paths, "atomic_write_text", fail)
        assert client.post("/api/finish-setup").status_code == 503
    assert cfg.get("first_run")
    assert not restarted
    assert client.post("/api/finish-setup").json["ok"]
    assert not cfg.get("first_run")
    assert restarted == [True]


def test_deleted_storage_total_counts_each_file_once(app_client, data_dir):
    from aegis.clips import Clip

    client, _, catalog, _ = app_client
    video = data_dir / "shared.mp4"
    video.write_bytes(b"123456")
    catalog.add(Clip(id="first", path=str(video), created=1, deleted=True))
    catalog.add(Clip(id="second", path=str(video), created=2, deleted=True))
    catalog.add(Clip(id="missing", path=str(data_dir / "missing.mp4"), created=3, deleted=True))

    result = client.get("/api/deleted-clips").get_json()
    assert len(result["clips"]) == 3
    assert result["total_bytes"] == 6
    assert result["reclaimable_bytes"] == 6
    assert {clip["id"]: clip["shared_file"] for clip in result["clips"]} == {
        "first": True, "second": True, "missing": False,
    }

    catalog.add(Clip(id="active", path=str(video), created=4))
    result = client.get("/api/deleted-clips").get_json()
    assert result["total_bytes"] == 6
    assert result["reclaimable_bytes"] == 0
