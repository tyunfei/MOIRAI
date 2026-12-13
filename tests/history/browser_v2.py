"""Optional Chromium integration test against local POSIX backend, not QNX."""
import subprocess,time,pathlib,urllib.request,urllib.error,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
preview=root/'build'/'preview';preview.mkdir(parents=True,exist_ok=True)
server=subprocess.Popen(['python','tools/serve.py','--port','8767'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def bridge(path,body=None):
 try:
  req=urllib.request.Request('http://127.0.0.1:8767'+path,data=body.encode() if body else None,headers={'Content-Type':'application/json'});r=urllib.request.urlopen(req);return {'ok':True,'body':json.load(r)}
 except urllib.error.HTTPError as e:return {'ok':False,'body':json.load(e)}
try:
 for _ in range(40):
  try:urllib.request.urlopen('http://127.0.0.1:8767/');break
  except OSError:time.sleep(.15)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.expose_function('apiBridge',bridge)
  html=(root/'web/index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','<style>'+(root/'web/style.css').read_text()+'</style>').replace('<script src="/app.js"></script>','<script>window.fetch=async(path,opts)=>{const r=await window.apiBridge(path,opts?.body||null);return {ok:r.ok,json:async()=>r.body}};</script><script>'+(root/'web/app.js').read_text()+'</script>')
  page.set_content(html);page.wait_for_function("document.querySelector('#utility').textContent==='160'");page.wait_for_timeout(600);page.screenshot(path=str(preview/'MOIRAI_2_Landing.png'));page.locator('.launch').click();page.wait_for_timeout(500);page.screenshot(path=str(preview/'MOIRAI_2_Mission_Control.png'));page.locator('#cell [data-inspect="wafer0"]').click();assert 'WAFER_A' in page.locator('#inspector').inner_text();page.locator('#zoom-in').click();page.locator('#scene-reset').click();page.locator('#run').click();page.wait_for_function("document.querySelector('#runstate').textContent==='TRACE VERIFIED'",timeout=15000);page.locator('.topnav [data-view="research"]').click();page.locator('#atlas-run').click();page.wait_for_function("document.querySelectorAll('.atlas-cell').length===63");page.locator('.atlas-cell').first.click();assert 'Deadline' in page.locator('#atlas-detail').inner_text();page.locator('#compare-run').click();page.wait_for_function("document.querySelector('#compare-result').textContent.includes('90')");page.locator('#bench').click();page.wait_for_function("document.querySelector('#bench-result').textContent.includes('3,000')");page.screenshot(path=str(preview/'MOIRAI_2_Research.png'),full_page=True);page.locator('.topnav [data-view="operate"]').click();page.locator('#preset').select_option('blocked');page.wait_for_function("document.querySelector('#verified').textContent==='BLOCK'");assert page.locator('#run').is_disabled();assert not errors,errors;browser.close();print('V2 browser PASS: landing, native-host compile, inspector, zoom, recovery replay, atlas, compare, benchmark, blocked state; no JS errors')
finally:server.terminate();server.wait()
