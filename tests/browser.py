"""Run against the local demo using Playwright and installed Chrome."""

from io import BytesIO

from PIL import Image
from playwright.sync_api import sync_playwright

buf = BytesIO()
Image.new("RGB", (640, 480), "navy").save(buf, "JPEG")
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width, height in [(390, 844), (1024, 1366), (1440, 900)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto("http://127.0.0.1:5057")
        for data in (b"bad", buf.getvalue(), buf.getvalue()):
            with page.expect_file_chooser() as dialog:
                page.locator("#choose").click()
            dialog.value.set_files(
                {"name": "photo.jpg", "mimeType": "image/jpeg", "buffer": data}
            )
            if data == b"bad":
                page.get_by_text("Cannot open", exact=False).wait_for()
                continue
            page.locator("#again").wait_for()
            page.wait_for_function(
                "document.querySelector('#preview').naturalWidth === 640"
            )
            assert page.locator("#label").inner_text() in ["Bus", "Lorry"]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator("#again").click()
        print("Passed", width, height)
        page.close()
    browser.close()
