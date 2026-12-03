"""Deterministic browser smoke of the synthetic fixture; not an agent run."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser()
parser.add_argument('--browser-executable')
parser.add_argument('--capture', action='store_true', help='Save a success screenshot')
args = parser.parse_args()
root = Path(__file__).resolve().parent
artifacts = Path(tempfile.mkdtemp(prefix='pskills-smoke-'))
# Do not forward host secrets or service configuration to the fixture.
env = {key: os.environ[key] for key in ('PATH', 'SystemRoot', 'WINDIR') if key in os.environ}
env.update(SANDBOX_HOST='127.0.0.1', SANDBOX_PORT='0')
server = subprocess.Popen(['node', str(root / 'fixture' / 'server.mjs')], env=env, stdout=subprocess.PIPE, text=True)
try:
    ready = server.stdout.readline().strip()
    if not ready.startswith('Sandbox ready http://127.0.0.1:'):
        raise RuntimeError('Fixture failed to start: ' + ready)
    url = ready.removeprefix('Sandbox ready ')
    with urlopen(url + '/health', timeout=5) as response:
        assert response.read() == b'{"status":"ok"}'
    print('PASS health')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser_executable)
        try:
            context = browser.new_context(viewport={'width': 360, 'height': 640}, service_workers='block')
            context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(url + '/') else route.abort())
            context.tracing.start(screenshots=True, snapshots=True)
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            try:
                page.goto(url)
                expect(page.get_by_role('listitem')).to_have_count(2)
                print('PASS synthetic seed')
                page.get_by_role('button', name='Create project').click()
                expect(page.get_by_role('status')).to_have_text('Project name is required.')
                expect(page.get_by_label('Project name')).to_be_focused()
                print('PASS required field and focus')
                page.get_by_label('Project name').fill('Orion Demo')
                page.get_by_label('Project name').press('Enter')
                expect(page.get_by_role('listitem')).to_have_count(3)
                expect(page.get_by_text('Orion Demo', exact=True)).to_be_visible()
                page.get_by_label('Project name').fill('orion demo')
                page.get_by_role('button', name='Create project').click()
                expect(page.get_by_role('status')).to_have_text('Project already exists.')
                expect(page.get_by_role('listitem')).to_have_count(3)
                print('PASS create and duplicate prevention')
                page.get_by_label('Filter projects').fill('missing')
                expect(page.get_by_text('No matching projects.')).to_be_visible()
                page.get_by_label('Filter projects').fill('atlas')
                expect(page.get_by_role('listitem')).to_have_text(['Atlas Demo'])
                print('PASS filter and empty state')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.reload()
                expect(page.get_by_role('listitem')).to_have_count(2)
                assert not errors, errors
                print('PASS mobile overflow, reset and page errors')
                if args.capture:
                    page.screenshot(path=artifacts / 'success.png')
                    print('Screenshot:', artifacts / 'success.png')
            except Exception as error:
                print('Smoke failure:', repr(error))
                try:
                    page.screenshot(path=artifacts / 'failure.png', timeout=3000)
                except Exception as capture_error:
                    print('Screenshot unavailable:', capture_error)
                finally:
                    context.tracing.stop(path=artifacts / 'trace.zip')
                    print('Failure evidence:', artifacts)
                raise
            else:
                context.tracing.stop()
            finally:
                context.close()
        finally:
            browser.close()
finally:
    server.terminate()
    try:
        server.wait(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait()
print('Sandbox smoke passed (6 checks).')
