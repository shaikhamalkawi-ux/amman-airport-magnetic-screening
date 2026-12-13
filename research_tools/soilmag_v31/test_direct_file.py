"""Direct local-file, offline smoke test of the public synthetic-only companion."""
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "docs/target-certification-v31/index.html"
with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
    tmp = Path(td)
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(offline=True, accept_downloads=True)
    page = context.new_page()
    errors, network = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: network.append(r.url) if r.url.startswith(("http:", "https:")) else None)
    page.goto(HTML.as_uri(), wait_until="load")
    assert page.url.startswith("file:"), page.url
    def result():
        page.locator("#result").wait_for(state="visible")
        with page.expect_download() as event:
            page.locator("#exportJSON").click()
        dest = tmp / "result.json"
        event.value.save_as(dest)
        return json.loads(dest.read_text())
    page.locator("#example").click()
    a = result()
    assert a["zero"]["depth"][0]["saving"] == [1, 1]
    assert a["critical"]["radius"] == "1/50"
    with page.expect_download() as event:
        page.locator("#xlsxTemplate").click()
    workbook = tmp / "example.xlsx"
    event.value.save_as(workbook)
    page.locator("#file").set_input_files(str(workbook))
    page.wait_for_function("!document.getElementById('run').disabled && !document.getElementById('dataset').textContent.startsWith('Reading ')")
    page.locator("#run").click()
    x = result()
    for key in ("input", "settings", "zero", "atCap", "critical", "events"):
        assert a[key] == x[key], key
    page.locator("#allReleases").check()
    assert page.locator("#release").is_disabled()
    page.locator("#run").click()
    four = result()
    assert [r["release"] for r in four["atCap"]["depth"]] == [1, 2, 4, 8]
    assert four["zero"]["status"] == "FAIL"
    assert four["critical"]["status"] == "NO_CERTIFICATE_AT_ZERO"
    assert not errors and not network, (errors, network)
    print("PASS: actual file:// navigation, offline example, exact critical radius, embedded XLSX roundtrip, four-release gate, no HTTP requests or page errors")
    browser.close()
