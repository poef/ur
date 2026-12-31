"""Run with Playwright and Chromium after building the illustrated editions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]


def check(browser, lang, book, width):
    web = root / "www" / lang / "index.html"
    assert web.read_bytes() == book.read_bytes()
    errors = []
    context = browser.new_context(viewport={"width": width, "height": 844},
                                  reduced_motion="reduce", offline=True)
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(book.as_uri() + "#workshop")
    expected = ["afterword-kit", "afterword-morgen", "afterword-auke"] if lang in ("fr", "en", "de", "es") else []
    assert page.locator("section[id^=afterword-]").evaluate_all("els => els.map(el => el.id)") == expected
    assert page.locator("a[data-target^=afterword-]").evaluate_all("els => els.map(el => el.dataset.target)") == expected
    expect(page.locator("#machine")).to_be_in_viewport()
    expect(page.locator("#words [data-l]")).to_have_count(8)
    expect(page.locator("#words [data-l].on").first).to_be_visible(timeout=10000)
    expect(page.locator(".transcript")).to_have_count(6)
    expect(page.locator("#ur")).to_have_count(1)
    count = 40
    expect(page.locator(".plate img")).to_have_count(count)
    assert page.eval_on_selector_all(".plate img", """async imgs => {
      await Promise.all(imgs.map(img => {img.loading='eager'; return img.decode()}));
      return imgs.every(img => img.naturalWidth && img.alt);
    }""")
    page.click("#open-settings")
    page.locator("#transcript").check()
    page.keyboard.press("Escape")
    expect(page.locator(".transcript").first).to_be_visible()
    page.click("#open-toc")
    page.click("#find-sussex")
    scene = page.frame_locator("#sussex iframe")
    expect(scene.locator("html")).to_have_attribute("lang", lang)
    expect(scene.locator("#count")).to_have_text("1 / 10")
    scene.locator("#pause").click()
    with page.expect_popup() as popup:
        scene.locator("#pair").click()
    mirror = popup.value
    expect(mirror.locator("html")).to_have_attribute("lang", lang)
    mirror.click("#key")
    mirror.close()
    scene.locator("#gift summary").click()
    scene.locator("#record").click()
    scene.locator("#key").press("Space", delay=150)
    scene.locator("#record").click()
    with page.expect_download() as save:
        scene.locator("#save").click()
    with TemporaryDirectory() as tmp:
        gift = Path(tmp) / save.value.suggested_filename
        save.value.save_as(gift)
        copy = context.new_page()
        copy.goto(gift.as_uri() + "#sussex")
        expect(copy.frame_locator("#sussex iframe").locator("#count")).to_have_text("1 / 10")
        assert copy.evaluate("document.documentElement.lang.split('-')[0]") == lang
        assert copy.evaluate("window.sussexBook.pulses.length") == 1
        copy.close()
    for i in range(10):
        expect(scene.locator("#count")).to_have_text(f"{i+1} / 10")
        scene.locator("#next").click()
    expect(page.locator("#after-sussex")).to_be_in_viewport()
    assert not errors, errors
    context.close()
    print(lang, width, count, "plates, workshop, prose, Sussex, gift and lunch OK")


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang, file, width in [("nl", "Translations/Ur-nl-leesproef.html", 390),
                              ("fr", "Translations/Ur-fr.html", 1280),
                              ("de", "Translations/Ur-de.html", 390),
                              ("de", "Translations/Ur-de.html", 1280),
                              ("es", "Translations/Ur-es.html", 390),
                              ("es", "Translations/Ur-es.html", 1280),
                              ("en", "Editions/Ur.html", 390)]:
        check(browser, lang, root / file, width)
    browser.close()
