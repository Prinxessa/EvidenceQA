import os
import threading

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app import app

server = make_server("127.0.0.1", 0, app)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as s:
    browser = s.chromium.launch(executable_path=os.getenv("BROWSER_BIN"))
    p = browser.new_page()
    p.goto(f"http://127.0.0.1:{server.server_port}")
    for files, q, expected in [
        (
            ["samples/check.pdf", "samples/Admissions.txt"],
            "What is the housing deposit?",
            "950 yuan",
        ),
        ([], "How much is the monthly housing rent?", "ABSTAINED"),
    ]:
        p.locator("[type=file]").set_input_files(files)
        p.locator("[name=q]").fill(q)
        p.locator("button").first.click()
        p.get_by_text(expected, exact=True).first.wait_for(timeout=120000)
        if files:
            assert "Page 2" in p.locator("article").inner_text()
            assert p.locator("mark").inner_text() == expected
    print("Browser QA passed", flush=True)
    p.locator('a[href="/comparison"]').click()
    p.wait_for_selector("tbody tr")
    p.go_back()
    p.locator('a[href="/dashboard"]').click()
    p.wait_for_selector("tbody tr")
    p.locator("input").press("ArrowRight")
    assert p.locator("output").inner_text() == "1"
    print("Dashboard passed")
    browser.close()
server.shutdown()
