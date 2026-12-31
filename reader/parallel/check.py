"""Offline smoke tests. Run build.py with and without --latin first."""
from os import getenv
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect

web = Path(__file__).resolve().parents[2] / "www"


def check(browser, folder, width):
    errors = []
    context = browser.new_context(offline=True, viewport={"width": width, "height": 844},
                                  reduced_motion="reduce")
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((web / folder / "index.html").as_uri())
    page.click(".start")
    expect(page.locator("#p1")).to_be_in_viewport()
    if width < 801:
        translation = page.locator("#p1 div+div")
        expect(translation).to_be_hidden()
        page.click("#p1")
        expect(translation).to_be_visible()
    page.select_option("#left", "la")
    page.click("#open")
    page.click('#toc a[href="#thomas-i"]')
    expect(page.locator("#title")).to_have_text("Thomas I")
    expect(page.locator("#p194 p").first).to_have_text("Est qui illud iterum videre velit.")
    page.locator(".roman").scroll_into_view_if_needed()
    page.evaluate("document.querySelector('.roman').decode()")
    page.select_option("#left", "fr")
    page.select_option("#right", "es")
    page.click("#swap")
    expect(page.locator("#left")).to_have_value("es")
    page.evaluate("""() => {
        for(const id of ids){
            current=id;
            render();
            if(document.documentElement.scrollWidth>innerWidth) throw Error('Overflow '+id);
            if(rows.length!==chapters[id].rows.length || !rows.every(r=>r.parentNode===book)) throw Error(id);
        }
    }""")
    if folder == "parallel":
        check_scenes(page, context)
    assert not errors, errors
    context.close()
    print(folder, width, "OK")


def check_scenes(page, context):
    for dest, count in [("ur", 18), ("workshop", 22)]:
        page.evaluate("dest => location.hash=dest", dest)
        expect(page.locator(".plate")).to_have_count(count)
        assert page.eval_on_selector_all(".plate img", """async imgs => {
            await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));
            return imgs.every(i=>i.naturalWidth&&i.alt)
        }""")
    expect(page.locator("#machine")).to_be_in_viewport()
    expect(page.locator("#words .on").first).to_be_visible(timeout=8000)
    page.evaluate("location.hash='sussex'")
    scene = page.frame_locator("#sussex iframe")
    expect(scene.locator("html")).to_have_attribute("lang", "es")
    scene.locator("#pause").click()
    with page.expect_popup() as popup:
        scene.locator("#pair").click()
    popup.value.click("#key")
    popup.value.close()
    scene.locator("#gift summary").click()
    scene.locator("#record").click()
    scene.locator("#key").press("Space", delay=150)
    scene.locator("#record").click()
    with page.expect_download() as save:
        scene.locator("#save").click()
    with TemporaryDirectory() as tmp:
        gift = Path(tmp) / "gift.html"
        save.value.save_as(gift)
        copy = context.new_page()
        copy.goto(gift.as_uri() + "#sussex")
        expect(copy.frame_locator("#sussex iframe").locator("#count")).to_have_text("1 / 10")
        assert copy.evaluate("window.sussexBook.pulses.length") == 1
        copy.click("#leave-sussex")
        copy.evaluate("location.hash='workshop'")
        expect(copy.locator("#words .on").first).to_be_visible(timeout=8000)
        copy.close()
    for i in range(10):
        expect(scene.locator("#count")).to_have_text(f"{i + 1} / 10")
        scene.locator("#next").click()
    expect(page.locator("#after-sussex")).to_be_in_viewport()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=getenv("CHROMIUM"))
        for edition in ("la", "parallel"):
            for width in (390, 1280):
                check(browser, edition, width)
        browser.close()
