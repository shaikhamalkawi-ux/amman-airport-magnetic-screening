"""Test actual v2.2 HTML offline. CI requires direct file navigation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,base64,re,argparse,tempfile,zipfile,io
p=argparse.ArgumentParser();p.add_argument('--require-file',action='store_true');p.add_argument('--browser-executable');a=p.parse_args()
root=Path(__file__).resolve().parents[2];app=root/'docs/target-certification-v22/index.html';html=app.read_text();wb=(app.parent/'SoilMag_Example.xlsx').read_bytes();assert base64.b64decode(re.search(r'<script id="workbook-base64" type="text/plain">(.*?)</script>',html,re.S)[1].strip())==wb
assert hashlib.sha256(wb).hexdigest()=='b251f7987d3566c6bf17554ae8a5e79dfa2c0782c31d60f461bfceaee6204ec4'
qa=[];errs=[];requests=[]
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
 if a.browser_executable:opts['executable_path']=a.browser_executable
 browser=pw.chromium.launch(**opts);ctx=browser.new_context(accept_downloads=True);ctx.set_offline(True)
 def setup():
  page=ctx.new_page();page.on('pageerror',lambda e:errs.append(str(e)));page.route('http**',lambda r:(requests.append(r.request.url),r.abort()));return page
 page=setup()
 try:
  page.goto(app.as_uri(),timeout=10000);page.locator('#results').wait_for(state='visible',timeout=20000);mode='PASS';qa.append('direct file open')
 except Exception as e:
  if a.require_file:raise
  mode='NOT VERIFIED: '+str(e).splitlines()[0];page.close();page=setup();page.set_content(html,wait_until='load')
 page.locator('#results').wait_for(state='visible',timeout=20000);old=page.locator('#saving').inner_text();qa.append('original coherent example offline')
 with page.expect_download() as d:page.click('#xlsxTemplate')
 path=Path(td)/'SoilMag_Example.xlsx';d.value.save_as(path);assert path.read_bytes()==wb;qa.append('embedded workbook download')
 page.select_option('#depthMode','local');page.locator('#localDepthResults').wait_for(state='visible');assert page.locator('#localDepthRows tr').count()==6;qa.append('local mode six rows')
 with page.expect_download() as x:page.click('#exportLocal')
 out=Path(td)/'local.json';x.value.save_as(out);r=json.loads(out.read_text());assert r['softwareVersion']=='2.2' and len(r['result']['rows'])==6;qa.append('local JSON export')
 page.locator('#xlsxfile').set_input_files(str(path));page.locator('#localDepthResults').wait_for(state='visible');assert page.locator('#localDepthRows tr').count()==6;qa.append('local XLSX roundtrip')
 page.select_option('#depthMode','global');page.locator('#results').wait_for(state='visible');assert page.locator('#saving').inner_text()==old;qa.append('global result unchanged')
 # Test highly tied family beyond global limit; local endpoints with reverse orders have a closed-form check at full recall.
 ids=[str(i) for i in range(1,33)];inp={'sources':[{'name':'Synthetic all-tied','chemistry':{'Zn':{i:'1' for i in ids}}}],'batches':[{'name':'Synthetic reverse','baseline':ids,'added':ids[::-1]}]}
 page.select_option('#depthMode','local');page.locator('#localDepthResults').wait_for(state='visible');page.locator('#custom').evaluate('(e)=>e.open=true');page.locator('#data').evaluate('(e)=>e.closest("details").open=true');page.locator('#data').fill(json.dumps(inp));page.locator('#target').fill('25');page.locator('#recovery').fill('100');page.locator('#release').select_option('1');page.click('#run');page.locator('#localDepthResults').wait_for(state='visible',timeout=15000)
 with page.expect_download() as x:page.click('#exportLocal')
 x.value.save_as(out);z=json.loads(out.read_text())['result']['rows'][0];assert z['states']==325 and z['saving']==[-24,24],z
 for name in ('minimum','maximum'):
  w=z[name];C=set(w['targets'][0]['targets']);assert len(C)==8;ds=[max(i+1 for i,s in enumerate(o) if s in C) for o in [ids,ids[::-1]]];assert ds==w['depths'];assert ds[0]-ds[1]==z['saving'][0 if name=='minimum' else 1]
 qa.append('large tied local exact formula and witnesses')
 page.select_option('#depthMode','global');page.locator('#error').wait_for(state='visible',timeout=15000);assert page.locator('#results').is_hidden();assert page.locator('#localDepthResults').is_hidden();qa.append('global cap fails closed, no local masquerade')
 page.click('#reset');page.locator('#results').wait_for(state='visible');assert page.locator('#saving').inner_text()==old;qa.append('reset restores example')
 page.select_option('#depthMode','local');page.locator('#localDepthResults').wait_for(state='visible');page.locator('#target').fill('50');assert page.locator('#localDepthResults').is_hidden();qa.append('stale results invalidated');page.click('#run');page.locator('#localDepthResults').wait_for(state='visible');qa.append('changed settings run')
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2');qa.append('mobile layout')
 assert not errs and not requests,(errs,requests);browser.close()
print(json.dumps(dict(status='PASS',direct_file_mode=mode,count=len(qa),checks=qa,network_requests=requests,page_errors=errs),indent=2))
