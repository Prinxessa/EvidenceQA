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
    # This PDF candidate scores about 5.96, just below the default cutoff.
    docs = ["samples/check.pdf", "samples/Admissions.txt"]
    deposit = "What is the housing deposit?"
    slider = p.locator("[name=t]")
    assert slider.input_value() == "6"
    for files, q, cutoff, expected in [
        (docs, deposit, "6", None),
        (docs, deposit, "0", "950 yuan"),
        ([], "How much is the monthly housing rent?", "6", None),
    ]:
        p.locator("[type=file]").set_input_files(files)
        p.locator("[name=q]").fill(q)
        slider.fill(cutoff)
        with p.expect_response("**/ask", timeout=120000) as pending:
            p.locator("form button").first.click()
        response = pending.value
        assert response.ok, response.text()
        result = response.json()
        assert result["threshold"] == float(cutoff)
        assert result["answer"] == expected, (q, cutoff, result)
        card = p.locator("#result article")
        card.wait_for()
        if files:
            assert "Page 2" in card.inner_text()
            assert result["best"]["answer"] == "950 yuan"
        if expected:
            assert card.locator("h2").inner_text() == expected
            assert card.locator("mark").inner_text() == expected
        else:
            assert card.locator("b").inner_text() == "ABSTAINED"
            assert card.locator("mark").count() == 0
    print("Browser QA passed", flush=True)
    p.locator('a[href="/comparison"]').click()
    p.wait_for_selector("tbody tr")
    for choice, count in [("avoid", 68), ("lost", 37), ("all", 2000)]:
        p.locator("#filter").select_option(choice)
        assert p.locator("#count").inner_text() == f"1 of {count}"
    assert "1 of 25" in p.locator("#change").inner_text()
    p.locator("#direction").select_option("loss")
    assert "1 of 8" in p.locator("#change").inner_text()
    p.go_back()
    p.locator('a[href="/dashboard"]').click()
    p.wait_for_selector("tbody tr")
    p.locator("input").press("ArrowRight")
    assert p.locator("output").inner_text() == "1"
    print("Dashboard passed")
    p.set_viewport_size({"width": 375, "height": 800})
    p.goto(f"http://127.0.0.1:{server.server_port}/docs/index.html")
    assert p.locator("#passage mark").inner_text() == "Maple Hall"
    p.get_by_text("Incomplete", exact=True).click()
    assert "4.80" in p.locator("#score").inner_text()
    p.get_by_text("Missing", exact=True).click()
    assert p.locator("#score").inner_text() == "NO KEYWORD MATCH"
    previous = p.locator("html").get_attribute("data-theme")
    p.locator("#theme").click()
    current = p.locator("html").get_attribute("data-theme")
    assert current != previous
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.locator('a[href="comparison.html#explore"]').click()
    p.wait_for_selector("#readout")
    assert p.locator("html").get_attribute("data-theme") == current
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.locator("#slider").press("ArrowRight")
    assert "Cutoff 3 " in p.locator("#readout").inner_text()
    print("Mobile demo passed")
    browser.close()
server.shutdown()
