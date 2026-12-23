"""Optional Chromium checks. Run python -m pytest tests/ui_browser.py with Playwright installed."""
import time
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def ui(browser, app_client, data_dir, request):
    from aegis.clips import Clip
    client, cfg, catalog, _ = app_client
    cfg.set("first_run", False)
    cfg.set("update.auto_check", False)
    width, clip_count = request.param
    for i in range(clip_count):
        path = data_dir / f"sample{i}.mp4"
        path.touch()
        catalog.add(Clip(id=f"sample{i}", path=str(path), created=time.time()-i,
                         title=f"Retake {i}", map_name="de_mirage", kills=i+1,
                         round_n=i+1, match_id="match", match_mode="competitive",
                         favorite=i == 1, collections=["Practice"] if i < 2 else []))
    server = make_server("127.0.0.1", 0, client.application, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    page = browser.new_page(base_url=f"http://127.0.0.1:{server.server_port}",
                            viewport={"width": width, "height": 720})
    page.set_default_timeout(3000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/api/logs", lambda route: route.fulfill(json={"lines": ["Buffer ready", "Audio connected"]}))
    try:
        yield page, cfg
        assert not errors
    finally:
        page.close()
        server.shutdown()
        server.server_close()
        thread.join()


def check_width(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url


def navigate_tab(page, tab):
    button = page.locator(f'[data-tab="{tab}"]')
    if not button.is_visible():
        page.locator('#railToggle').click()
    button.click()
    return button


def open_settings_from_nav(page):
    link = page.locator('#mainNav a')
    if not link.is_visible():
        page.locator('#railToggle').click()
    link.click()


@pytest.mark.parametrize("ui", [(320, 2)], indirect=True)
def test_compact_menu_preview(ui):
    page, _ = ui
    page.goto("/")
    page.screenshot(path=".tmp-ui-validation/nav-320-closed.png")
    expect(page.locator("#railToggle")).to_have_attribute("aria-expanded", "false")
    expect(page.locator("#mainNav")).to_be_hidden()
    page.locator("#railToggle").click()
    page.screenshot(path=".tmp-ui-validation/nav-320-open.png")
    expect(page.locator("#mainNav")).to_be_visible()
    page.locator('[data-tab="matches"]').focus()
    page.keyboard.press("Enter")
    expect(page.locator("#pageTitle")).to_have_text("Matches")
    expect(page.locator("#railToggle")).to_have_attribute("aria-expanded", "false")
    expect(page.locator("#railToggle")).to_be_focused()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 48), (390, 48)], indirect=True)
def test_library_long_titles_and_full_page_fit_compact_window(ui):
    page, _ = ui
    page.goto("/")
    expect(page.locator("#clipGrid .card")).to_have_count(12)
    for _ in range(3):
        page.locator("#moreClips").click()
    expect(page.locator("#clipGrid .card")).to_have_count(48)
    page.locator("#clipGrid .card .title").evaluate_all(
        "titles => titles.forEach(el => el.textContent = 'Long match title ' + 'unbrokenfilename'.repeat(12))"
    )
    check_width(page)
    assert page.locator("#clipGrid .card").evaluate_all(
        "cards => cards.every(card => card.scrollWidth <= card.clientWidth)"
    )


@pytest.mark.parametrize("ui", [(390, 4), (800, 4)], indirect=True)
@pytest.mark.parametrize("zoom", [1.25, 1.5])
def test_dashboard_tabs_at_zoom(ui, zoom):
    page, _ = ui
    page.goto("/")
    page.evaluate("value => document.body.style.zoom = value", zoom)
    for tab in ("clips", "matches", "collections", "favorites", "logs"):
        navigate_tab(page, tab)
        check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
@pytest.mark.parametrize("response", [{"error": "Update service unavailable"}, {}])
def test_update_progress_error_allows_retry(ui, response):
    page, _ = ui
    page.goto("/")
    page.route("**/api/update/progress", lambda route: route.fulfill(json=response))
    page.evaluate("pollUpdate()")
    expect(page.locator("#upBtn")).to_be_enabled()
    expect(page.locator("#upBtn")).to_have_text("Retry update")
    expect(page.locator("#upDismiss")).to_be_visible()
    expect(page.locator("#upBar")).to_be_hidden()
    check_width(page)


@pytest.mark.parametrize("ui", [(280, 4), (390, 4)], indirect=True)
def test_short_window_tabs_and_settings(ui):
    page, _ = ui
    page.set_viewport_size({"width": page.viewport_size["width"], "height": 300})
    page.goto("/")
    for tab, title in (("clips", "Clip library"), ("matches", "Matches"),
                       ("collections", "Collections"), ("favorites", "Favorites"),
                       ("logs", "Activity")):
        button = page.locator(f'[data-tab="{tab}"]')
        navigate_tab(page, tab)
        expect(button).to_have_attribute("aria-current", "page")
        expect(page.locator("#pageTitle")).to_have_text(title)
        check_width(page)
    if not page.locator("#mainNav a").is_visible():
        page.locator("#railToggle").click()
    page.locator("#mainNav a").click()
    for section in ("connection", "recording", "highlights", "storage", "sharing", "capture-test"):
        page.locator("#settingsSection").select_option(section)
        expect(page.locator(f"#{section}")).to_be_visible()
        check_width(page)


@pytest.mark.parametrize("ui", [(320, 1)], indirect=True)
def test_trim_controls_stack_in_small_player(ui):
    page, _ = ui
    page.goto("/")
    page.evaluate("""() => {
      document.querySelector('#modal').showModal();
      document.querySelector('#trimEditor').hidden = false;
      document.querySelector('#trimEditor').open = true;
    }""")
    start = page.locator("#trimStart").bounding_box()
    end = page.locator("#trimEnd").bounding_box()
    assert end["y"] > start["y"] + start["height"]
    check_width(page)


@pytest.mark.parametrize("ui", [(280, 4)], indirect=True)
def test_compact_window_navigation(ui):
    page, _ = ui
    page.goto("/#logs")
    expect(page.locator("#pageTitle")).to_have_text("Activity")
    page.locator("#railToggle").click()
    assert page.evaluate("""() => {
      const rail = document.querySelector('.rail').getBoundingClientRect();
      const active = document.querySelector('[data-tab=logs]').getBoundingClientRect();
      return active.left >= rail.left && active.right <= rail.right;
    }""")
    for tab, title in [("matches", "Matches"), ("collections", "Collections"),
                       ("favorites", "Favorites"), ("logs", "Activity"),
                       ("clips", "Clip library")]:
        navigate_tab(page, tab)
        expect(page.locator("#pageTitle")).to_have_text(title)
        check_width(page)
    page.locator("#railToggle").click()
    expect(page.locator("#desktop")).to_have_attribute("data-rail", "expanded")
    check_width(page)
    open_settings_from_nav(page)
    for section in ("connection", "recording", "highlights", "storage", "sharing", "capture-test"):
        page.locator("#settingsSection").select_option(section)
        expect(page.locator(f"#{section}")).to_be_visible()
        check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_compact_navigation_keeps_settings_visible_with_larger_targets(ui):
    page, _ = ui
    page.goto("/")
    page.locator("#railToggle").click()
    assert page.locator('[data-tab="clips"]').bounding_box()["width"] >= 36
    assert page.evaluate("""() => {
      const rail = document.querySelector('.rail').getBoundingClientRect();
      const settings = document.querySelector('#mainNav a').getBoundingClientRect();
      return settings.left >= rail.left && settings.right <= rail.right;
    }""")
    check_width(page)


@pytest.mark.parametrize("ui", [(560, 4)], indirect=True)
def test_tab_filters_survive_navigation_and_settings(ui):
    page, _ = ui
    page.goto("/")
    page.locator("#clipSearch").fill("round 4")
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    navigate_tab(page, 'matches')
    expect(page.locator("#clipGrid .card")).to_have_count(4)
    page.locator("#clipSearch").fill("round 2")
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    navigate_tab(page, 'clips')
    expect(page.locator("#clipSearch")).to_have_value("round 4")
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    open_settings_from_nav(page)
    page.locator("#backToLibrary").click()
    expect(page.locator("#clipSearch")).to_have_value("round 4")
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 4)], indirect=True)
def test_collection_select_all_can_be_cleared(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'collections')
    select = page.locator("#selectCollection")
    select.click()
    expect(select).to_have_text("Clear this collection")
    expect(page.locator("#batchSelection")).to_be_visible()
    select.click()
    expect(select).to_have_text("Select this collection")
    expect(page.locator("#batchSelection")).to_be_hidden()
    page.locator("#clipSearch").fill("round 1")
    expect(select).to_have_text("Select these results")
    select.click()
    expect(select).to_have_text("Clear these results")
    page.locator("#clearBatch").click()
    expect(select).to_have_text("Select these results")
    expect(page.locator("#batchSelection")).to_be_hidden()
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 8)], indirect=True)
def test_dense_match_can_jump_to_round(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    picker = page.locator('.match-round-nav select')
    expect(picker).to_be_visible()
    expect(page.locator('.match-round').first).to_have_attribute('open', '')
    expect(page.locator('.match-round').nth(1)).not_to_have_attribute('open', '')
    picker.select_option('8')
    target = page.locator('.match-round[data-round="8"]')
    expect(target).to_be_in_viewport()
    assert target.evaluate("el => el.getBoundingClientRect().top") >= picker.evaluate(
        "el => el.closest('.match-round-nav').getBoundingClientRect().bottom")
    expect(target.locator('h3')).to_be_focused()
    expect(target.locator('.card')).to_have_count(1)
    expect(picker).to_have_value("")
    page.evaluate("window.scrollTo(0, 0)")
    picker.select_option('8')
    expect(target).to_be_in_viewport()
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 8)], indirect=True)
def test_match_rounds_can_collapse_and_jump_reopens_target(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    rounds = page.locator('.match-round')
    expect(rounds).to_have_count(8)
    page.locator('[data-toggle-rounds]').click()
    expect(rounds.first).not_to_have_attribute('open', '')
    expect(rounds.first.locator('.card')).to_be_hidden()
    page.locator('.match-round-nav select').select_option('8')
    expect(rounds.nth(7)).to_have_attribute('open', '')
    expect(rounds.nth(7).locator('.card')).to_be_visible()
    page.locator('[data-toggle-rounds]').click()
    expect(rounds.nth(7)).not_to_have_attribute('open', '')
    page.locator('[data-toggle-rounds]').click()
    for round_panel in rounds.all():
        expect(round_panel).to_have_attribute('open', '')
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 4)], indirect=True)
def test_collection_selection_preserves_clips_outside_view(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    page.locator("#toggleClipSelection").click()
    page.locator('#clipGrid .card[data-id="sample3"] [data-batch-select]').check()
    navigate_tab(page, 'collections')
    select = page.locator("#selectCollection")
    select.click()
    expect(page.locator("#batchCount")).to_contain_text("3 clips selected")
    select.click()
    expect(page.locator("#batchCount")).to_contain_text("1 clip selected")
    navigate_tab(page, 'matches')
    expect(page.locator('#clipGrid .card[data-id="sample3"] [data-batch-select]')).to_be_checked()
    check_width(page)


@pytest.mark.parametrize("ui", [(800, 4)], indirect=True)
def test_clearing_batch_selection_updates_match_control(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    page.locator("#toggleClipSelection").click()
    match_control = page.locator("[data-select-match]")
    match_control.click()
    expect(match_control).to_have_text("Clear this match")
    page.locator("#clearBatch").click()
    expect(match_control).to_have_text("Select all clips in this match")
    page.locator("#toggleClipSelection").click()


@pytest.mark.parametrize("ui", [(320, 4)], indirect=True)
def test_match_cards_remain_compact_in_small_window(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    card = page.locator(".match-round .card").first
    assert card.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 2
    check_width(page)


@pytest.mark.parametrize("ui", [(800, 4)], indirect=True)
def test_match_bulk_trash_and_deleted_actions(ui):
    page, _ = ui
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto("/")
    navigate_tab(page, 'matches')
    page.locator("#toggleClipSelection").click()
    page.locator("[data-select-match]").click()
    expect(page.locator("#batchCount")).to_contain_text("4 clips selected")
    page.locator("[data-select-match]").click()
    cards = page.locator("#clipGrid .card")
    cards.nth(0).locator("[data-batch-select]").check()
    cards.nth(2).locator("[data-batch-select]").check()
    expect(page.locator("#batchCount")).to_contain_text("2 clips selected")
    page.locator("#trashSelected").click()
    expect(page.locator("#clipGrid .card")).to_have_count(2)
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(2)
    expect(page.locator("#deletedToolbarActions")).to_be_visible()
    page.locator("#selectAllDeleted").click()
    assert page.locator("#deletedBulk").evaluate("el => el.compareDocumentPosition(document.querySelector('#deletedList')) & Node.DOCUMENT_POSITION_FOLLOWING")
    page.locator("#restoreSelected").click()
    expect(page.locator("#deletedList li")).to_have_count(0)
    expect(page.locator("#deletedEmpty")).to_be_visible()
    expect(page.locator("#deletedToolbarActions")).to_be_hidden()
    page.locator("#closeDeleted").click()
    expect(page.locator("#clipGrid .card")).to_have_count(4)
    page.locator("#clipGrid .card").first.locator("[data-batch-select]").check()
    page.locator("#clipGrid .card").nth(2).locator("[data-batch-select]").check()
    page.locator("#trashSelected").click()
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(2)
    page.locator("#deletedList input[type=checkbox]").first.check()
    page.locator("#deleteSelected").click()
    expect(page.locator("#deletedList li")).to_have_count(1)
    page.locator("#deletedList li").get_by_role("button", name="Delete permanently").click()
    expect(page.locator("#deletedList li")).to_have_count(0)
    expect(page.locator("#deletedSummary")).to_have_text("No deleted clips.")
    expect(page.locator("#deletedEmpty")).to_be_visible()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 4)], indirect=True)
def test_batch_trash_explains_favorite_protection(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    page.locator("#toggleClipSelection").click()
    page.locator("#clipGrid .card").nth(1).locator("[data-batch-select]").check()
    button = page.locator("#trashSelected")
    expect(button).to_be_disabled()
    expect(button).to_have_text("Favorites stay protected")
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 4)], indirect=True)
def test_hiding_batch_checkboxes_keeps_selection(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    toggle = page.locator("#toggleClipSelection")
    toggle.click()
    page.locator("#clipGrid .card").first.locator("[data-batch-select]").check()
    expect(page.locator("#batchSelection")).to_be_visible()
    expect(toggle).to_have_text("Hide checkboxes")
    toggle.click()
    expect(page.locator("#batchSelection")).to_be_visible()
    expect(toggle).to_have_text("Select clips")
    toggle.click()
    expect(page.locator("#clipGrid [data-batch-select]:checked")).to_have_count(1)
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 4), (800, 4)], indirect=True)
def test_card_more_is_anchored_without_moving_grid(ui):
    page, _ = ui
    page.goto("/")
    cards = page.locator("#clipGrid .card")
    before = cards.nth(2).bounding_box()["y"]
    more = cards.first.locator(".card-more")
    more.locator("summary").click()
    expect(more).to_have_attribute("open", "")
    assert cards.nth(2).bounding_box()["y"] == before
    assert more.locator(".card-more-actions").evaluate("el => {const r=el.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}")
    page.locator("#pageTitle").click()
    expect(more).not_to_have_attribute("open", "")
    more.locator("summary").click()
    more.locator("summary").press("Escape")
    expect(more).not_to_have_attribute("open", "")
    expect(more.locator("summary")).to_be_focused()
    more.locator("summary").click()
    more.locator("[data-rename]").focus()
    page.evaluate("window.dispatchEvent(new Event('resize'))")
    expect(more).not_to_have_attribute("open", "")
    expect(more.locator("summary")).to_be_focused()


@pytest.mark.parametrize("ui", [(390, 4)], indirect=True)
def test_share_dialog_in_short_window(ui):
    page, _ = ui
    page.set_viewport_size({"width": 390, "height": 300})
    page.goto("/")
    page.locator("#clipGrid .card [data-share]").first.click()
    dialog = page.locator("#shareDialog")
    expect(dialog).to_be_visible()
    assert dialog.evaluate("el => el.getBoundingClientRect().height <= innerHeight - 20")
    expect(page.locator("#downloadClip")).to_be_visible()
    expect(page.locator("#setupShareDestinations")).to_be_visible()
    expect(page.locator("#setupShareDestinations")).to_have_attribute("href", "/setup#sharing")
    page.locator("#shareCopySummary").click()
    expect(page.locator("#prepareCopy")).to_be_visible()
    page.locator("#closeShare").click()
    expect(dialog).to_be_hidden()


@pytest.mark.parametrize("ui", [(390, 4)], indirect=True)
def test_dialogs_reachable_at_zoom(ui):
    page, _ = ui
    page.set_viewport_size({"width": 390, "height": 300})
    page.goto("/")
    page.evaluate("document.body.style.zoom = '1.5'")
    for dialog_id, action_id in (("modal", "modalClose"), ("shareDialog", "closeShare"),
                                 ("collectionDialog", "closeCollection"), ("deletedDialog", "closeDeleted")):
        page.evaluate("id => document.getElementById(id).showModal()", dialog_id)
        dialog = page.locator("#" + dialog_id)
        action = page.locator("#" + action_id)
        action.scroll_into_view_if_needed()
        expect(action).to_be_visible()
        action.click()
        expect(dialog).to_be_hidden()


@pytest.mark.parametrize("ui", [(390, 4)], indirect=True)
def test_collection_dialog_in_short_window(ui):
    page, _ = ui
    page.set_viewport_size({"width": 390, "height": 300})
    page.goto("/")
    expect(page.locator('#clipGrid .card')).to_have_count(4)
    page.evaluate("openCollections('sample0')")
    dialog = page.locator("#collectionDialog")
    expect(dialog).to_be_visible()
    assert dialog.evaluate("el => el.getBoundingClientRect().height <= innerHeight - 20")
    page.locator("#closeCollection").click()
    expect(dialog).to_be_hidden()


@pytest.mark.parametrize("ui", [(320, 2)], indirect=True)
def test_deleted_selection_and_failed_refresh(ui):
    page, _ = ui
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto("/")
    first = page.locator("#clipGrid .card").first
    first.locator(".card-more summary").click()
    first.locator("[data-delete]").click()
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(1)
    expect(page.locator("#deletedToolbarActions")).to_be_hidden()
    page.locator("#deletedList input[type=checkbox]").check()
    expect(page.locator("#deletedBulk")).to_be_visible()
    expect(page.locator("#deletedList li .dialog-actions")).to_be_hidden()
    check_width(page)
    page.route("**/api/deleted-clips", lambda route: route.fulfill(status=503, json={"error": "Drive unavailable"}))
    page.evaluate("loadDeletedClips()")
    expect(page.locator("#deletedList li")).to_have_count(0)
    expect(page.locator("#deletedBulk")).to_be_hidden()
    expect(page.locator("#deletedStatus")).to_have_text("Drive unavailable")
    expect(page.locator("#deletedEmpty")).to_be_hidden()
    expect(page.locator("#deletedToolbarActions")).to_be_hidden()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 2)], indirect=True)
def test_deleted_bulk_keeps_refresh_error_visible(ui):
    page, _ = ui
    page.goto("/")
    first = page.locator("#clipGrid .card").first
    first.locator(".card-more summary").click()
    first.locator("[data-delete]").click()
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(1)
    page.locator("#deletedList input[type=checkbox]").check()
    page.route("**/api/deleted-clips", lambda route: route.fulfill(status=503, json={"error": "Drive unavailable"}))
    page.locator("#restoreSelected").click()
    expect(page.locator("#deletedStatus")).to_have_text("Drive unavailable")
    expect(page.locator("#retryDeleted")).to_be_visible()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 4), (390, 4), (800, 4), (1440, 4)], indirect=True)
def test_library(ui):
    page, _ = ui
    page.goto("/")
    find = page.locator
    if page.viewport_size["width"] == 320:
        expect(find("#desktop")).to_have_attribute("data-rail", "compact")
        find("#railToggle").click()
        expect(find("#desktop")).to_have_attribute("data-rail", "expanded")
        page.reload()
        expect(find("#desktop")).to_have_attribute("data-rail", "expanded")
        find("#railToggle").click()
        expect(find("#desktop")).to_have_attribute("data-rail", "compact")
    cards = find("#clipGrid .card")
    expect(cards).to_have_count(4)
    check_width(page)
    find("#openDeleted").click()
    expect(find("#deletedDialog")).to_be_visible()
    find("#closeDeleted").click()


    find("#clipSearch").fill("Retake")
    find("#libraryRefine summary").click()
    find("#clipFilter").select_option("multi")
    expect(cards).to_have_count(3)
    find("#clipSort").select_option("kills")
    expect(cards.first).to_contain_text("Retake 3")
    find("#resetRefine").click()
    expect(cards).to_have_count(4)
    expect(find("#clipSearch")).to_have_value("Retake")
    find("#clearClipFilters").click()
    find("#libraryRefine summary").click()
    find("#clipFilter").press("Escape")
    expect(find("#libraryRefine summary")).to_be_focused()
    find("#clipSearch").fill("no-results-expected")
    find("[data-clear-filters]").click()
    expect(cards).to_have_count(4)
    find("#clipSearch").fill("no-results-expected")
    find("#clipSearch").press("Escape")
    expect(find("#clipSearch")).to_have_value("")
    expect(cards).to_have_count(4)
    for tab, count in [("matches", 4), ("collections", 2), ("favorites", 1), ("logs", 0)]:
        button = find(f'[data-tab="{tab}"]')
        navigate_tab(page, tab)
        expect(button).to_have_attribute("aria-current", "page")
        if count:
            expect(cards).to_have_count(count)
        if tab == "matches":
            cards.first.locator(".card-more summary").click()
            check_width(page)
            cards.first.locator("[data-collection]").click()
            expect(find("#collectionDialog")).to_be_visible()
            find("#closeCollection").click()
            cards.first.locator("[data-share]").click()
            expect(find("#shareDialog")).to_be_visible()
            find("#closeShare").click()
            rounds = find(".match-round")
            expect(rounds).to_have_count(4)
            expect(rounds.first.locator(".round-count")).to_have_text("1 clip")
            if page.viewport_size["width"] >= 1440:
                assert rounds.nth(2).bounding_box()["y"] == rounds.first.bounding_box()["y"]
        if tab == "logs":
            expect(find("#activityLogDetails")).not_to_have_attribute("open", "")
            find("#activityLogDetails summary").click()
            expect(find("#logBox")).to_contain_text("Buffer ready")
            assert find("#logBox").bounding_box()["height"] < 200
        check_width(page)
    find("#logSearch").fill("AUDIO")
    expect(find("#logBox")).to_have_text("Audio connected")
    expect(find("#logMatches")).to_have_text("1 of 2 entries match")
    find("#logSearch").fill("missing")
    expect(find("#logBox")).to_contain_text("No matching")
    expect(find("#logMatches")).to_have_text("0 of 2 entries match")
    find("#logSearch").press("Escape")
    expect(find("#logSearch")).to_have_value("")
    expect(find("#logBox")).to_contain_text("Buffer ready")
    expect(find("#logMatches")).to_be_hidden()
    find("#appHealth summary").click()
    check_width(page)
    open_settings_from_nav(page)
    expect(find("#backToLibrary")).to_contain_text("Activity")
    find("#backToLibrary").click()
    expect(find("#pageTitle")).to_have_text("Activity")


@pytest.mark.parametrize("ui", [(800, 0)], indirect=True)
def test_settings_navigation_in_short_window(ui):
    page, _ = ui
    page.set_viewport_size({"width": 800, "height": 300})
    page.goto("/setup")
    nav = page.locator("#settingsNav")
    assert nav.evaluate("el => el.scrollHeight > el.clientHeight")
    nav.locator('a[href="#capture-test"]').click()
    expect(page.locator("#capture-test")).to_be_visible()
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 0)], indirect=True)
def test_activity_shows_specific_problem_and_repairs_connection(ui):
    page, _ = ui
    calls = [0]

    def diagnostics(route):
        calls[0] += 1
        check = ({"code": "connection_file", "title": "Automatic highlights are not connected",
                  "detail": "Repair the connection, then restart CS2.",
                  "action": "Repair connection", "href": "/setup#connection"}
                 if calls[0] == 1 else
                 {"code": "game_updates", "title": "CS2 is not sending game updates",
                  "detail": "Close CS2 completely and launch it again.",
                  "action": "Connection settings", "href": "/setup#connection"})
        route.fulfill(json={"checks": [check] if calls[0] < 3 else [], "cs2_running": True,
                            "game_updates_connected": calls[0] >= 3})

    page.route("**/api/diagnostics", diagnostics)
    page.route("**/api/install-gsi", lambda route: route.fulfill(
        json={"ok": True, "restart_required": True}))
    page.goto("/#logs")
    expect(page.locator("#diagnosisSummary")).to_have_text("Automatic highlights are not connected")
    expect(page.locator("#diagnosisList")).to_contain_text("Automatic highlights are not connected")
    page.locator("#showRecorderLog").click()
    expect(page.locator("#activityLogDetails")).to_have_attribute("open", "")
    expect(page.locator("#diagnosisList .diagnosis-next")).to_have_text("What to do")
    expect(page.locator("#diagnosisList a")).to_have_attribute("href", "/setup?from=logs#connection")
    page.get_by_role("button", name="Repair connection").click()
    expect(page.locator("#diagnosisAction")).to_contain_text("Close CS2 completely")
    expect(page.locator("#diagnosisList")).to_contain_text("CS2 is not sending game updates")
    check_width(page)
    page.locator("#diagnosisList a").click()
    expect(page.locator("#connection")).to_be_visible()
    page.locator("#backToLibrary").click()
    expect(page.locator("#pageTitle")).to_have_text("Activity")
    page.locator("#refreshDiagnosis").click()
    expect(page.locator("#diagnosisSummary")).to_contain_text("All set")
    expect(page.locator("#diagnosisAction")).to_be_empty()


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_reports_all_set_and_excluded_highlights(ui):
    page, _ = ui
    page.route("**/api/diagnostics", lambda route: route.fulfill(json={
        "checks": [], "cs2_running": True, "game_updates_connected": True,
        "automatic_highlights": False, "capture": {"state": "ready", "audio_source": "off"}}))
    page.goto("/#logs")
    expect(page.locator("#diagnosisSummary")).to_contain_text("All set for manual replays")
    expect(page.locator("#highlightSettingsLink")).to_be_visible()
    expect(page.locator("#highlightSettingsLink")).to_have_attribute("href", "/setup?from=logs#highlights")
    expect(page.locator("#diagnosisSummary")).to_contain_text("Recording audio is off")
    expect(page.locator("#diagnosisList")).to_be_empty()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_repair_result_remains_visible_after_resolved_recheck(ui):
    page, _ = ui
    calls = [0]

    def diagnostics(route):
        calls[0] += 1
        checks = ([{"code": "connection_file", "title": "Connection missing",
                    "detail": "Repair it.", "action": "Repair connection",
                    "href": "/setup#connection"}] if calls[0] == 1 else [])
        route.fulfill(json={"checks": checks, "cs2_running": True,
                            "game_updates_connected": calls[0] > 1})

    page.route("**/api/diagnostics", diagnostics)
    page.route("**/api/install-gsi", lambda route: route.fulfill(
        json={"ok": True, "restart_required": True}))
    page.goto("/#logs")
    page.get_by_role("button", name="Repair connection").click()
    expect(page.locator("#diagnosisSummary")).to_contain_text("All set")
    expect(page.locator("#diagnosisAction")).to_contain_text("Close CS2 completely")


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_waiting_for_game_is_not_labeled_ready(ui):
    page, _ = ui
    page.route("**/api/diagnostics", lambda route: route.fulfill(json={
        "checks": [], "cs2_running": False, "game_updates_connected": False,
        "capture": {"state": "ready", "audio_source": "desktop"}}))
    page.goto("/#logs")
    expect(page.locator("#diagnosisKicker")).to_have_text("Waiting for CS2")
    expect(page.locator("#diagnosisSummary")).to_contain_text("Launch CS2")
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_waiting_message_matches_label_while_buffer_starts(ui):
    page, _ = ui
    page.route("**/api/diagnostics", lambda route: route.fulfill(json={
        "checks": [], "cs2_running": False, "game_updates_connected": False,
        "capture": {"state": "starting", "audio_source": "desktop"}}))
    page.goto("/#logs")
    expect(page.locator("#diagnosisKicker")).to_have_text("Waiting for CS2")
    expect(page.locator("#diagnosisSummary")).to_contain_text("Launch CS2")


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_recovers_without_leaving_tab(ui):
    page, _ = ui
    page.clock.install()
    calls = [0]

    def diagnostics(route):
        calls[0] += 1
        checks = ([{"code": "game_updates", "title": "CS2 updates stopped",
                    "detail": "Restart CS2.", "action": "Connection settings",
                    "href": "/setup#connection"}] if calls[0] == 1 else [])
        route.fulfill(json={"checks": checks, "cs2_running": True,
                            "game_updates_connected": calls[0] > 1})

    page.route("**/api/diagnostics", diagnostics)
    page.goto("/#logs")
    expect(page.locator("#diagnosisKicker")).to_have_text("Needs attention")
    page.clock.fast_forward(21000)
    expect(page.locator("#diagnosisKicker")).to_have_text("Ready")
    assert calls[0] >= 2


@pytest.mark.parametrize("capture_state,label", [("starting", "Starting"), ("paused_window", "Paused")])
@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_capture_transition_is_not_labeled_ready(ui, capture_state, label):
    page, _ = ui
    page.route("**/api/diagnostics", lambda route: route.fulfill(json={
        "checks": [], "cs2_running": True, "game_updates_connected": True,
        "capture": {"state": capture_state, "audio_source": "desktop"}}))
    page.goto("/#logs")
    expect(page.locator("#diagnosisKicker")).to_have_text(label)
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 0)], indirect=True)
def test_copy_diagnostics_refreshes_the_visible_check(ui):
    page, _ = ui
    calls = [0]

    def diagnostics(route):
        calls[0] += 1
        checks = ([{"code": "game_updates", "title": "CS2 is not sending game updates",
                    "detail": "Restart CS2.", "action": "Connection settings",
                    "href": "/setup#connection"}] if calls[0] == 1 else [])
        route.fulfill(json={"checks": checks, "cs2_running": True,
                            "game_updates_connected": calls[0] > 1,
                            "automatic_highlights": True})

    page.route("**/api/diagnostics", diagnostics)
    page.goto("/#logs")
    expect(page.locator("#diagnosisSummary")).to_have_text("CS2 is not sending game updates")
    page.locator("#activityLogDetails summary").click()
    page.locator("#copyDiagnostics").click()
    expect(page.locator("#diagnosisSummary")).to_contain_text("All set")
    assert calls[0] == 2


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_long_repair_error_fits_compact_window(ui):
    page, _ = ui
    page.route("**/api/diagnostics", lambda route: route.fulfill(json={
        "checks": [{"code": "connection_file", "title": "Connection file missing",
                    "detail": "Repair the connection.", "action": "Repair connection",
                    "href": "/setup#connection"}], "cs2_running": False}))
    page.route("**/api/install-gsi", lambda route: route.fulfill(
        status=500, json={"error": "No access " + "unbrokenpath" * 30}))
    page.goto("/#logs")
    page.get_by_role("button", name="Repair connection").click()
    expect(page.locator("#diagnosisAction")).to_contain_text("No access")
    check_width(page)
    page.route("**/api/logs", lambda route: route.fulfill(
        status=500, json={"error": "Log error " + "unbrokenpath" * 30}))
    page.locator("#activityLogDetails summary").click()
    page.evaluate("loadLogs()")
    expect(page.locator("#logStatus")).to_contain_text("Log error")
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_settings_search_leads_to_shortcut_enable_switch(ui):
    page, _ = ui
    page.goto("/setup")
    page.locator("#findSetting").fill("shortcut combination")
    page.get_by_role("button", name="Recording · Shortcut combination").click()
    expect(page.locator("#recording")).to_be_visible()
    expect(page.locator("#enableReplayHotkey")).to_be_focused()
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 0), (800, 0)], indirect=True)
def test_settings_sections_at_large_zoom(ui):
    page, _ = ui
    page.goto("/setup")
    page.evaluate("document.body.style.zoom = '1.5'")
    for section in ("connection", "recording", "highlights", "storage", "sharing", "capture-test"):
        if page.locator("#settingsSection").is_visible():
            page.locator("#settingsSection").select_option(section)
        else:
            page.locator(f'#settingsNav a[href="#{section}"]').click()
        expect(page.locator(f"#{section}")).to_be_visible()
        check_width(page)


@pytest.mark.parametrize("ui", [(390, 0), (1200, 0)], indirect=True)
def test_settings_shell_preserves_compact_return_and_desktop_navigation(ui):
    page, _ = ui
    page.goto("/setup?from=matches")
    expect(page.locator("#backToLibrary")).to_have_attribute("href", "/#matches")
    if page.viewport_size["width"] < 900:
        expect(page.locator("#setupShell .rail")).to_be_hidden()
    else:
        expect(page.locator("#setupShell .rail")).to_be_visible()
        expect(page.locator('#setupShell .rail a[aria-current="page"]')).to_have_attribute("href", "/setup")
        expect(page.locator("#setupShell .rail-foot")).to_contain_text("Version ")
        assert "%FILM_ICON%" not in page.locator("#setupShell .rail").inner_text()
        expect(page.locator("#settingsMainNav .ico")).to_have_count(6)
        page.locator("#settingsRailToggle").click()
        expect(page.locator("#setupShell")).to_have_attribute("data-rail", "compact")
        page.reload()
        expect(page.locator("#setupShell")).to_have_attribute("data-rail", "compact")
        page.locator("#settingsRailToggle").click()
        expect(page.locator("#setupShell")).to_have_attribute("data-rail", "expanded")
        dialogs = []
        page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
        page.locator("#rec_clip").fill("45")
        page.locator('#settingsMainNav a[href="/#matches"]').click()
        assert dialogs == ["Leave settings? Any unsaved changes will be lost."]
        assert page.url.endswith("/setup?from=matches")
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0), (390, 0)], indirect=True)
def test_settings_long_labels_and_paths_fit_compact_window(ui):
    page, _ = ui
    page.goto("/setup#storage")
    page.locator(".row label").first.evaluate(
        "el => el.textContent = 'Longsettinglabel'.repeat(12)"
    )
    page.locator(".row small").first.evaluate(
        "el => el.textContent = 'C:/' + 'verylongfoldername'.repeat(15)"
    )
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 0)], indirect=True)
def test_audio_off_explains_silent_clips_and_window_choice(ui):
    page, _ = ui
    page.goto("/setup#recording")
    expect(page.locator("#audio_source")).to_have_value("off")
    expect(page.locator("#audioSourceHelp")).to_contain_text("clips without sound")
    page.locator("#rec_window").check()
    expect(page.locator("#audioSourceHelp")).to_contain_text("turn off window capture")
    expect(page.locator('#audio_source option[value="desktop"]')).to_be_disabled()
    check_width(page)


@pytest.mark.parametrize("ui", [(390, 0)], indirect=True)
def test_settings_refresh_error_offers_retry(ui):
    page, _ = ui
    page.goto("/setup")
    expect(page.locator("#recording")).to_be_visible()
    page.route("**/api/config", lambda route: route.fulfill(status=503, json={"error": "Settings unavailable"}))
    page.evaluate("loadExisting()")
    expect(page.locator("#saveOut")).to_have_text("Settings unavailable")
    expect(page.locator("#retrySettings")).to_be_visible()
    page.unroute("**/api/config")
    page.locator("#retrySettings").click()
    expect(page.locator("#retrySettings")).to_be_hidden()
    expect(page.locator("#saveOut")).not_to_have_text("Settings unavailable")
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_activity_refresh_error_keeps_log_and_retries(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'logs')
    page.locator("#activityLogDetails summary").click()
    expect(page.locator("#logBox")).to_contain_text("Buffer ready")

    def failed_log(route):
        route.fulfill(status=503, json={"error": "Recorder log unavailable"})

    page.route("**/api/logs", failed_log)
    page.evaluate("loadLogs()")
    expect(page.locator("#logStatus")).to_have_text("Recorder log unavailable")
    expect(page.locator("#retryLogs")).to_be_visible()
    expect(page.locator("#logBox")).to_contain_text("Buffer ready")
    page.unroute("**/api/logs", failed_log)
    page.locator("#retryLogs").click()
    expect(page.locator("#retryLogs")).to_be_hidden()
    expect(page.locator("#logStatus")).to_be_hidden()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 4), (390, 4), (800, 4), (1440, 4)], indirect=True)
def test_settings(ui):
    page, cfg = ui
    find = page.locator
    page.goto("/setup")
    expect(find("#backToLibrary")).to_be_visible()
    expect(find("#setupSteps")).to_be_hidden()
    for section in ["connection", "recording", "highlights", "storage", "sharing", "capture-test"]:
        if find("#settingsSection").is_visible():
            find("#settingsSection").select_option(section)
        else:
            find(f'#settingsNav a[href="#{section}"]').click()
        expect(find(f"#{section}")).to_be_visible()
        check_width(page)
        if section == "recording":
            find("#enableReplayHotkey").check()
            expect(find("#finishBtn")).to_be_disabled()
            expect(find("#saveOut")).to_be_visible()
            find("#replay_hotkey").press("Control+Alt+F9")
            expect(find("#finishBtn")).to_be_enabled()
            find("#enableReplayHotkey").uncheck()
    cfg.set("first_run", True)
    page.goto("/setup")
    expect(find("#setupShell .rail")).to_be_hidden()
    expect(find(".settings-section-picker")).to_be_hidden()
    expect(find(".project-card")).to_be_hidden()
    expect(find("#setupProgress")).to_contain_text("Step 1 of 4")
    expect(find("#finishBtn")).to_be_hidden()
    expect(find("#setupNext")).to_be_hidden()
    page.route("**/api/detect", lambda route: route.fulfill(json={
        "cs2_cfg_dir": "C:\\CS2\\game\\csgo\\cfg", "gsi_installed": True,
        "ffmpeg": "ffmpeg.exe", "encoder": "", "obs_replay_dir": ""}))
    find("#scanBtn").click()
    expect(find("#setupNext")).to_be_visible()
    for section in ["recording", "highlights", "capture-test"]:
        find("#setupNext").click()
        expect(find(f"#{section}")).to_be_visible()
        check_width(page)
    expect(find("#finishBtn")).to_be_visible()
    find("#setupPrevious").click()
    find("#moreSetupSettings").click()
    expect(find("#setupProgress")).to_have_text("Step 3 of 6")
    find("#setupNext").click()
    expect(find("#storage")).to_be_visible()
    find("#moreSetupSettings").click()
    expect(find("#highlights")).to_be_visible()
    expect(find("#setupProgress")).to_have_text("Step 3 of 4")


@pytest.mark.parametrize("ui", [(800, 0)], indirect=True)
def test_first_run_requires_real_cs2_connection(ui, data_dir):
    page, cfg = ui
    cfg_dir = data_dir / "game" / "csgo" / "cfg"
    cfg_dir.mkdir(parents=True)
    cfg.set("engine.cs2_cfg_dir", str(cfg_dir))
    cfg.set("first_run", True)
    page.goto("/setup")
    expect(page.locator("#finishBtn")).to_be_hidden()
    expect(page.locator("#settingsActions")).to_be_hidden()
    expect(page.locator("#setupNext")).to_be_hidden()
    page.locator("#connectBtn").click()
    expect(page.locator("#setupNext")).to_be_visible()
    expect(page.locator("#gsiOut")).to_contain_text("close it completely and launch it again")
    assert (cfg_dir / "gamestate_integration_aegis_clipper.cfg").is_file()
    for _ in range(3):
        page.locator("#setupNext").click()
    expect(page.locator("#capture-test")).to_be_visible()
    expect(page.locator("#finishBtn")).to_be_visible()
    expect(page.locator("#settingsActions")).to_be_visible()
    check_width(page)


@pytest.mark.parametrize("ui", [(320, 0), (1024, 0)], indirect=True)
def test_empty_library(ui):
    page, _ = ui
    page.goto("/")
    find = page.locator
    expect(find("#clipGrid .empty")).to_be_visible()
    expect(find("#clipGrid .empty")).to_contain_text("test replay to check video and sound")
    for tab in ["matches", "favorites", "collections"]:
        navigate_tab(page, tab)
        expect(find("#clipSearchBox")).to_be_hidden()
        expect(find("#libraryRefine")).to_be_hidden()
        check_width(page)
        expect(find("#clipGrid .empty a")).to_have_attribute("href", "/setup#capture-test")


@pytest.mark.parametrize("ui", [(560, 1)], indirect=True)
def test_library_refresh_keeps_keyboard_focus(ui, app_client, data_dir):
    from aegis.clips import Clip

    page, _ = ui
    catalog = app_client[2]
    page.goto("/")
    cards = page.locator("#clipGrid .card")
    expect(cards).to_have_count(1)
    cards.first.locator(".thumb").focus()
    path = data_dir / "new-clip.mp4"
    path.touch()
    catalog.add(Clip(id="new-clip", path=str(path), created=time.time(),
                     title="New clip", map_name="de_mirage"))
    page.evaluate("loadClips()")
    expect(cards).to_have_count(1)
    expect(cards.first.locator(".thumb")).to_be_focused()


    expect(page.locator("#clipUpdateNotice")).to_be_visible()
    page.locator("#clipSearch").focus()
    expect(cards).to_have_count(2)
    expect(page.locator("#clipUpdateNotice")).to_be_hidden()
    cards.first.locator(".thumb").focus()
    path2 = data_dir / "third-clip.mp4"
    path2.touch()
    catalog.add(Clip(id="third-clip", path=str(path2), created=time.time() + 1,
                     title="Third clip", map_name="de_mirage"))
    page.evaluate("loadClips()")
    expect(cards).to_have_count(2)
    focused_id = cards.first.get_attribute("data-id")
    cards.first.locator(".thumb").press("Enter")
    expect(page.locator("#modal")).to_be_visible()
    page.locator("#modalClose").click()
    expect(cards).to_have_count(3)
    expect(page.locator(f'#clipGrid .card[data-id="{focused_id}"] .thumb')).to_be_focused()
    path3 = data_dir / "fourth-clip.mp4"
    path3.touch()
    catalog.add(Clip(id="fourth-clip", path=str(path3), created=time.time() + 2,
                     title="Fourth clip", map_name="de_mirage"))
    page.evaluate("loadClips()")
    expect(page.locator("#clipUpdateNotice")).to_be_visible()
    page.locator("#showClipUpdates").click()
    expect(cards).to_have_count(4)
    expect(page.locator("#clipUpdateNotice")).to_be_hidden()
    expect(cards.first.locator(".thumb")).to_be_focused()


@pytest.mark.parametrize("ui", [(560, 0)], indirect=True)
def test_settings_save_and_discard(ui):
    page, _ = ui
    page.goto("/setup#storage")
    budget = page.locator("#clipBudget")
    expect(budget).to_be_visible()
    budget.fill("5")
    expect(page.locator("#finishBtn")).to_be_enabled()
    page.locator("#finishBtn").click()
    expect(page.locator("#toast")).to_have_text("Settings saved.")
    expect(page.locator("#settingsActions")).to_be_hidden()
    page.reload()
    expect(budget).to_have_value("5")
    budget.fill("6")
    expect(page.locator("#discardBtn")).to_be_visible()
    page.locator("#discardBtn").click()
    expect(budget).to_have_value("5")
    expect(page.locator("#toast")).to_have_text("Changes discarded.")
    expect(page.locator("#settingsActions")).to_be_hidden()


@pytest.mark.parametrize("ui", [(560, 2)], indirect=True)
def test_favorites_and_collections_actions(ui):
    page, _ = ui
    page.goto("/")
    clip = page.locator('#clipGrid .card[data-id="sample0"]')
    expect(clip.locator('[data-fav]')).to_be_visible()
    expect(clip.locator('.card-more')).not_to_have_attribute('open', '')
    clip.locator("[data-fav]").click()
    expect(clip.locator("[data-fav]")).to_have_text("Remove from Favorites")
    navigate_tab(page, 'favorites')
    expect(page.locator("#clipGrid .card")).to_have_count(2)
    clip = page.locator('#clipGrid .card[data-id="sample0"]')
    clip.locator("[data-fav]").click()
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    expect(page.locator("#clipGrid .card [data-fav]")).to_be_focused()
    navigate_tab(page, 'clips')
    clip = page.locator('#clipGrid .card[data-id="sample0"]')
    clip.locator(".card-more summary").click()
    clip.locator("[data-collection]").click()
    expect(page.locator("#collectionDialog")).to_be_visible()
    page.locator("#newCollection").fill("Review")
    page.locator("#saveCollection").click()
    expect(page.locator("#collectionDialog")).to_be_hidden()
    navigate_tab(page, 'collections')
    page.locator("#collectionFilter").select_option("Review")
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    expect(page.locator('#clipGrid .card[data-id="sample0"]')).to_be_visible()


@pytest.mark.parametrize("ui", [(560, 1)], indirect=True)
def test_share_progress_lasts_until_request_finishes(ui):
    page, _ = ui
    page.goto("/")
    pending = []
    page.route("**/api/clips/sample0/share", lambda route: pending.append(route))
    page.locator('#clipGrid .card[data-id="sample0"] [data-share]').click()
    expect(page.locator("#shareDialog")).to_be_visible()
    page.locator("#sendClip").evaluate("button => button.hidden = false")
    page.locator("#sendClip").click()
    expect(page.locator("#shareDialog")).to_be_hidden()
    expect(page.locator("#shareProgress")).to_be_visible()
    page.wait_for_timeout(100)
    assert len(pending) == 1
    pending[0].fulfill(json={"results": {"discord": "ok"}})
    expect(page.locator("#shareProgress")).to_be_hidden()
    expect(page.locator("#toast")).to_contain_text("discord")

@pytest.mark.parametrize("ui", [(320, 24), (1440, 24)], indirect=True)
def test_clip_library_shows_manageable_first_page(ui):
    page, _ = ui
    page.goto("/")
    expect(page.locator("#clipGrid .card")).to_have_count(12)
    expect(page.locator("#moreClips")).to_have_text("Show more clips (12 remaining)")
    page.locator("#moreClips").click()
    expect(page.locator("#clipGrid .card")).to_have_count(24)
    expect(page.locator("#moreClips")).to_be_hidden()
    check_width(page)

@pytest.mark.parametrize("ui", [(320, 4)], indirect=True)
def test_clip_library_bulk_trash_uses_filtered_results_and_protects_favorites(ui):
    page, _ = ui
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto("/")
    page.locator("#clipSearch").fill("round 2")
    page.locator("#selectClipResults").click()
    expect(page.locator("#batchCount")).to_contain_text("1 clip selected")
    expect(page.locator("#trashSelected")).to_be_disabled()
    page.locator("#clearBatch").click()
    page.locator("#clipSearch").fill("round 3")
    page.locator("#selectClipResults").click()
    expect(page.locator("#batchExportOptions")).to_be_hidden()
    page.locator("#trashSelected").click()
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(1)

@pytest.mark.parametrize("ui", [(320, 24)], indirect=True)
def test_clip_library_select_results_includes_unloaded_cards(ui):
    page, _ = ui
    page.goto("/")
    expect(page.locator("#clipGrid .card")).to_have_count(12)
    page.locator("#selectClipResults").click()
    expect(page.locator("#batchCount")).to_contain_text("24 clips selected")
    expect(page.locator("#selectClipResults")).to_have_text("Clear results")
    page.locator("#selectClipResults").click()
    expect(page.locator("#batchSelection")).to_be_hidden()

@pytest.mark.parametrize("ui", [(320, 4)], indirect=True)
def test_bulk_trash_keeps_favorites_and_moves_other_selected_clips(ui):
    page, _ = ui
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto("/")
    page.locator("#selectClipResults").click()
    expect(page.locator("#trashSelected")).to_have_text("Trash 3 other clips")
    page.locator("#trashSelected").click()
    expect(page.locator("#clipGrid .card")).to_have_count(1)
    expect(page.locator("#clipGrid .card").first).to_contain_text("Retake 1")
    expect(page.locator("#batchSelection")).to_be_hidden()
    page.locator("#openDeleted").click()
    expect(page.locator("#deletedList li")).to_have_count(3)

@pytest.mark.parametrize("ui", [(320, 8)], indirect=True)
def test_match_search_selects_only_visible_results(ui):
    page, _ = ui
    page.goto("/")
    navigate_tab(page, 'matches')
    page.locator('#clipSearch').fill('round 2')
    page.locator('#toggleClipSelection').click()
    select = page.locator('[data-select-match]')
    expect(select).to_have_text('Select 1 matching clip')
    select.click()
    expect(page.locator('#batchCount')).to_contain_text('1 clip selected')
    page.locator('#clipSearch').fill('')
    expect(page.locator('#clipGrid [data-batch-select]:checked')).to_have_count(1)

@pytest.mark.parametrize("ui", [(320, 0)], indirect=True)
def test_first_collection_can_be_started_from_empty_collections(ui, app_client, data_dir):
    from aegis.clips import Clip
    page, _ = ui
    _, _, catalog, _ = app_client
    path = data_dir / 'first.mp4'
    path.touch()
    catalog.add(Clip(id='first', path=str(path), created=time.time(), title='First clip', collections=[]))
    page.goto('/')
    navigate_tab(page, 'collections')
    page.locator('[data-create-collection]').click()
    expect(page.locator('#collectionDialog')).to_be_visible()
    expect(page.locator('#collectionClipTitle')).to_contain_text('First clip')

@pytest.mark.parametrize("ui", [(320, 2), (1440, 2)], indirect=True)
def test_player_actions_open_share_and_collection_dialogs(ui):
    page, _ = ui
    page.goto('/')
    page.locator('#clipGrid .card [data-play]').first.click()
    expect(page.locator('#modal')).to_be_visible()
    page.locator('#playerShare').click()
    expect(page.locator('#modal')).to_be_hidden()
    expect(page.locator('#shareDialog')).to_be_visible()
    page.locator('#closeShare').click()
    page.locator('#clipGrid .card [data-play]').first.click()
    page.locator('#playerOrganize').click()
    expect(page.locator('#collectionDialog')).to_be_visible()
    check_width(page)
