"""Run after analyze.py with Pandoc and Playwright Chromium installed."""

import os
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

html = subprocess.check_output(["pandoc", "REPORT.md", "-t", "html5"]).decode()
style = """@page{size:A4;margin:18mm}body{font:11pt/1.43 Arial;color:#203536}
h1,h2,h3{color:#10574d;line-height:1.2;break-after:avoid}h1{font:27pt Georgia;margin:0}
h2{font-size:17pt}p{orphans:3;widows:3}table{width:100%;font-size:9pt;border-collapse:collapse}
td,th{padding:5px;border-bottom:1px solid #ccc}th{background:#165a52;color:white}
tr:nth-child(even){background:#eef4f1}figure{margin:12px 0;break-inside:avoid;text-align:center}
img{width:90%}figcaption{font-size:9pt}a{color:#155f5a}"""
with sync_playwright() as w:
    b = w.chromium.launch(executable_path=os.getenv("BROWSER_BIN"))
    p = b.new_page()
    p.goto(Path("REPORT.md").resolve().as_uri())
    p.set_content("<style>" + style + "</style>" + html)
    assert (
        p.evaluate("Array.from(document.images).filter(x=>x.naturalWidth>0).length")
        == 2
    )
    p.pdf(
        path="EvidenceQA_Report.pdf", print_background=True, prefer_css_page_size=True
    )
    b.close()
