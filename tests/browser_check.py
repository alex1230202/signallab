"""Optional UI smoke test: requires Playwright and its Chromium browser."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import shutil

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1440, 'height': 1080}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:3000/')
    page.wait_for_function("document.querySelector('#status').textContent === 'Transmission complete'")
    assert page.locator('.metric').count() == 4
    page.get_by_role('button', name='Run SNR sweep').click()
    page.wait_for_function("document.querySelector('#status').textContent === 'Sweep complete'")
    assert page.locator('#ber').is_visible()
    assert not page.locator('#sweep-empty').is_visible()
    with page.expect_download() as download:
        page.locator('#export-csv').click()
    text = Path(download.value.path()).read_text()
    assert len(text.splitlines()) == 9 and 'ci95_high' in text
    with page.expect_download() as download:
        page.locator('#export-json').click()
    output = json.loads(Path(download.value.path()).read_text())
    assert output['config']['seed'] == 42 and output['metrics']['bits'] == 41600
    page.screenshot(path='/workspace/signallab/docs/dashboard.png', full_page=True)
    page.get_by_role('button', name='Remove the cyclic prefix').click()
    page.wait_for_function("document.querySelector('#status').textContent === 'Transmission complete'")
    assert page.locator('#notice').is_visible()
    page.select_option('#modulation', '16-QAM')
    page.get_by_role('button', name='Run transmission').click()
    page.wait_for_function("document.querySelector('#status').textContent === 'Transmission complete'")
    assert '16-QAM' in page.locator('#run-details').inner_text()
    response = page.request.post('http://127.0.0.1:3000/api/simulate',data={'symbols':10000000})
    assert response.status == 400
    response = page.request.post('http://127.0.0.1:3000/api/missing',data={})
    assert response.status == 404
    for width in (390, 768):
        page.set_viewport_size({'width':width,'height':844})
        page.wait_for_timeout(200)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), f'Overflow at {width}'
    page.screenshot(path='/workspace/signallab/docs/mobile.png', full_page=True)
    assert not errors, errors
    browser.close()
print('Browser checks passed: rendering, sweep, downloads, presets, 16-QAM, invalid API requests, responsive layouts.')
