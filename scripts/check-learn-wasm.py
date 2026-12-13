"""Exercise the interactive Learn lessons against a running or deployed site."""

import argparse
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("site", help="site root, including any deployment prefix")
parser.add_argument("--chromium", help="optional path to a Chromium executable")
args = parser.parse_args()


def control_layout(viewer):
    """Measure relative to the canvas so scrolling does not affect the comparison."""
    return viewer.evaluate("""figure => {
        const frame = figure.querySelector('canvas').getBoundingClientRect()
        return Array.from(figure.querySelectorAll('input, select, button, output'), element => {
            const r = element.getBoundingClientRect()
            return [r.left - frame.left, r.top - frame.bottom, r.width, r.height].map(Math.round)
        })
    }""")


def check_view(page, slug, initial, changed, start_label, controls, reopen=None):
    page.goto(urljoin(args.site.rstrip("/") + "/", f"learn/{slug}.html"))
    viewer = page.locator(".learn-wasm")
    start = viewer.get_by_role("button", name=start_label)
    figure = viewer.get_by_role("img")
    expect(figure).to_be_visible()
    start.click()
    output = viewer.locator("output")
    expect(output).to_contain_text(initial, timeout=90000)
    canvas = viewer.locator("canvas")
    before = canvas.screenshot()
    layout = control_layout(viewer)
    role, label, value = controls
    control = viewer.get_by_role(role, name=label)
    if role == "combobox":
        control.select_option(value)
    else:
        control.fill(value)
    expect(output).to_contain_text(changed)
    assert before != canvas.screenshot(), f"{slug} did not redraw"
    assert control_layout(viewer) == layout, f"{slug} controls moved when the value changed"
    if slug == "beam-vibration":
        viewer.get_by_role("slider").fill("-1.5")
        assert control_layout(viewer) == layout
        viewer.get_by_role("slider").fill("0")
        expect(output).to_contain_text("0.00 to 0.00")
    elif slug == "lorenz-occupancy":
        before = canvas.screenshot()
        viewer.get_by_role("checkbox").check()
        assert before != canvas.screenshot(), "Trajectory overlay did not redraw"
    elif slug == "car-parallel-coordinates":
        economy = viewer.get_by_role("slider", name="Minimum economy")
        economy.fill("9")
        assert control_layout(viewer) == layout
        economy.fill("30")
        viewer.locator("summary").click()
        expect(viewer.get_by_role("listitem")).to_have_count(64)
        viewer.get_by_role("slider", name="Maximum weight").fill("1500")
        expect(output).to_contain_text("0 of 398")
        expect(viewer.get_by_role("listitem")).to_have_count(0)
    elif slug == "image-spectrum":
        viewer.get_by_role("combobox", name="Stripe period").select_option("8")
        viewer.get_by_role("combobox", name="Remove frequency pair").select_option("64")
        expect(output).to_contain_text("±128 cycles · RMS error 28.284")
        viewer.get_by_role("combobox", name="Remove frequency pair").select_option("128")
        expect(output).to_contain_text(reopen)
    assert control_layout(viewer) == layout, f"{slug} controls moved after further interaction"
    if start_label == "Explore in 3D":
        viewer.get_by_role("button", name="Reset camera").click()
    viewer.get_by_role("button", name="Show figure").click()
    expect(figure).to_be_visible()
    expect(canvas).to_have_count(0)
    start.click()
    expect(output).to_contain_text(reopen or changed, timeout=90000)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=args.chromium)
    for width in (1200, 390):
        context = browser.new_context(viewport={"width": width, "height": 850}, has_touch=width == 390)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if "ERR|" in message.text else None)
        check_view(page, "spring-tube", "3 sides · 722 triangles", "24 sides · 5,804 triangles", "Explore in 3D",
                   ("slider", "Cross-section sides", "24"))
        check_view(page, "beam-vibration", "1.50 to 1.50", "-1.49 to 1.50", "Explore in 3D",
                   ("combobox", "Vibration mode", "mode3"), "0.00 to 0.00")
        check_view(page, "point-load-tensors", "0.033 to 2.547", "0.021 to 0.102", "Explore in 3D",
                   ("slider", "Slice", "0"))
        check_view(page, "ct-tissue-lens", "384,196 exterior triangles · 13,610", "324,193 exterior triangles · 21,476",
                   "Explore in 3D", ("slider", "Lens position", "100"))
        check_view(page, "lorenz-occupancy", "29,516 triangles", "18,528 triangles", "Explore in 3D",
                   ("slider", "Minimum visits", "7"))
        check_view(page, "car-parallel-coordinates", "80 of 398", "64 of 398", "Brush the records",
                   ("slider", "Maximum weight", "2200"), "0 of 398")
        check_view(page, "image-spectrum", "±64 cycles · RMS error 0.040", "±64 cycles · RMS error 28.284",
                   "Filter the image", ("combobox", "Remove frequency pair", "0"), "±128 cycles · RMS error 0.042")
        assert not errors, errors
        print(f"Seven interactive lessons passed at {width}px", flush=True)
        context.close()
    browser.close()
