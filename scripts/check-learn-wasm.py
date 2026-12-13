"""Exercise both interactive Learn lessons against a running or deployed site."""

import argparse
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("site", help="site root, including any deployment prefix")
parser.add_argument("--chromium", help="optional path to a Chromium executable")
args = parser.parse_args()


def check_view(page, slug, initial, changed):
    page.goto(urljoin(args.site.rstrip("/") + "/", f"learn/{slug}.html"))
    viewer = page.locator(".learn-wasm")
    start = viewer.get_by_role("button", name="Explore in 3D")
    figure = viewer.get_by_role("img")
    expect(figure).to_be_visible()
    start.click()
    output = viewer.locator("output")
    expect(output).to_contain_text(initial, timeout=90000)
    canvas = viewer.locator("canvas")
    before = canvas.screenshot()
    if slug == "beam-vibration":
        viewer.get_by_role("combobox").select_option("mode3")
    else:
        viewer.get_by_role("slider").fill("0")
    expect(output).to_contain_text(changed)
    assert before != canvas.screenshot(), f"{slug} did not redraw"
    if slug == "beam-vibration":
        viewer.get_by_role("slider").fill("0")
        expect(output).to_contain_text("0.00 to 0.00")
    viewer.get_by_role("button", name="Reset camera").click()
    viewer.get_by_role("button", name="Show figure").click()
    expect(figure).to_be_visible()
    expect(canvas).to_have_count(0)
    start.click()
    expect(canvas).to_be_visible(timeout=90000)
    expect(output).to_contain_text("0.00 to 0.00" if slug == "beam-vibration" else changed)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=args.chromium)
    for width in (1200, 390):
        context = browser.new_context(viewport={"width": width, "height": 850}, has_touch=width == 390)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if "ERR|" in message.text else None)
        check_view(page, "beam-vibration", "1.50 to 1.50", "-1.49 to 1.50")
        check_view(page, "point-load-tensors", "0.033 to 2.547", "0.021 to 0.102")
        assert not errors, errors
        print(f"Both viewers passed at {width}px")
        context.close()
    browser.close()
