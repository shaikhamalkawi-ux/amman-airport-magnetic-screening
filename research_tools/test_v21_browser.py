#!/usr/bin/env python3
"""Browser tests for standalone SoilMag v2.1, including XLSX round trips.
Install Playwright and Chromium separately for tests, not for the HTML app.
Use --browser-executable to select an installed Chromium executable.
The offline document harness aborts all HTTP(S) requests. A direct file:// test
is attempted and reported independently (some managed environments prohibit it).
"""
import argparse,base64,copy,csv,hashlib,io,json,re,tempfile,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_v21_audits import threshold_fixture
ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'docs/target-certification'

def modify_xlsx(data,transform):
    # Test fixtures only: deliberate OOXML changes to exercise the import parser.
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        out=io.BytesIO()
        with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as w:
            for n in z.namelist():w.writestr(n,transform(n,z.read(n)))
        return out.getvalue()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--browser-executable');ap.add_argument('--out',type=Path);ap.add_argument('--require-file',action='store_true');args=ap.parse_args();out=args.out
    if out:out.mkdir(parents=True,exist_ok=True)
    app=APP/'index.html';html=app.read_text();wb=(APP/'SoilMag_Example.xlsx').read_bytes();sample=json.loads((APP/'example.json').read_text());errors=[];checks=[];requests=[];file_mode='NOT RUN'
    with sync_playwright() as pw:
        opts={'headless':True,'args':['--no-sandbox']}
        if args.browser_executable:opts['executable_path']=args.browser_executable
        browser=pw.chromium.launch(**opts)
        def setup(viewport):
            page=browser.new_page(viewport=viewport,accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.route('http**',lambda route:(requests.append(route.request.url),route.abort()));return page
        page=setup({'width':1440,'height':1000})
        try:
            page.goto(app.resolve().as_uri(),timeout=8000);expect(page.locator('#results')).to_be_visible(timeout=12000);file_mode='PASS';checks.append('direct file:// open')
        except Exception as e:
            # Do not bypass managed browser policies; test self-contained HTML directly.
            file_mode='NOT VERIFIED: '+str(e).splitlines()[0];
            if args.require_file:raise
            page.close();page=setup({'width':1440,'height':1000});page.set_content(html)
        expect(page.locator('#results')).to_be_visible(timeout=15000);expect(page.locator('#saving')).to_have_text('-1 to 0');expect(page.locator('#worlds')).to_have_text('2');checks.append('automatic synthetic example with network blocked')
        assert page.locator('#xlsxTemplate').is_visible() and page.locator('#openXlsx').is_visible();checks.append('visible single-workbook workflow')
        if out:page.screenshot(path=str(out/'desktop_top.png'));page.screenshot(path=str(out/'desktop_full.png'),full_page=True)
        with page.expect_download() as d:page.locator('#xlsxTemplate').click()
        assert Path(d.value.path()).read_bytes()==wb;checks.append('actual embedded XLSX download matches archived workbook')
        def import_workbook(data,name='example.xlsx',valid=True):
            page.locator('#xlsxfile').set_input_files(dict(name=name,mimeType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',buffer=data))
            if valid:expect(page.locator('#results')).to_be_visible(timeout=12000);expect(page.locator('#workbookStatus')).to_contain_text('Validated:')
            else:expect(page.locator('#error')).to_be_visible(timeout=12000);expect(page.locator('#results')).to_be_hidden();expect(page.locator('#export')).to_be_disabled()
        import_workbook(wb);expect(page.locator('#saving')).to_have_text('-1 to 0');checks.append('one-file Excel import reproduces exact example')
        with page.expect_download() as d:page.locator('#export').click()
        r=json.loads(Path(d.value.path()).read_text());assert r['input']==sample and r['softwareVersion']=='2.1' and 'weightRobustness'in r['result'] and 'sourceOrder'in r['result'];checks.append('full JSON export includes exact new diagnostic fields')
        # Modified ordinary numeric cell and Excel-style shared-string/inline-text entries.
        def modify(n,b):
            if n=='xl/worksheets/sheet2.xml':
                x=b.decode();x=re.sub(r'(<x:c r="D2"[^>]*?) t="str"><x:v>90</x:v>',r'\1 t="n"><x:v>9.15E1</x:v>',x,count=1);x=re.sub(r'(<x:c r="A2"[^>]*?) t="str"><x:v>Reference A</x:v>',r'\1 t="s"><x:v>0</x:v>',x,count=1);x=re.sub(r'(<x:c r="B2"[^>]*?) t="str"><x:v>Zn</x:v>',r'\1 t="inlineStr"><x:is><x:t>Zn</x:t></x:is>',x,count=1);return x.encode()
            if n=='xl/sharedStrings.xml':return b'<?xml version="1.0" encoding="utf-8"?><x:sst xmlns:x="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><x:si><x:t>Reference A</x:t></x:si></x:sst>'
            return b
        edited=modify_xlsx(wb,modify);import_workbook(edited,'edited.xlsx');x=json.loads(page.locator('#data').input_value());assert x['sources'][0]['chemistry']['Zn']['A']=='91.5';expect(page.locator('#datasetLabel')).to_contain_text('User data');checks.append('edited XLSX: shared string, inline text and exact decimal exponent import')
        formula=modify_xlsx(wb,lambda n,b:re.sub(rb'(<x:c r="D2"[^>]*>)(<x:v>90</x:v>)',rb'\1<x:f>1+89</x:f>\2',b,count=1) if n=='xl/worksheets/sheet2.xml' else b)
        import_workbook(formula,'formula.xlsx',False);expect(page.locator('#error')).to_contain_text('Formula cells');checks.append('formula workbook rejected, no stale certificate')
        missing=modify_xlsx(wb,lambda n,b:re.sub(rb'<x:c r="D2"[^>]*>.*?</x:c>',b'',b,count=1) if n=='xl/worksheets/sheet2.xml' else b)
        import_workbook(missing,'missing.xlsx',False);expect(page.locator('#error')).to_contain_text('missing value');checks.append('incomplete workbook rejected')
        import_workbook(b'not a zip','corrupt.xlsx',False);checks.append('invalid XLSX rejected')
        page.locator('#run').click();expect(page.locator('#results')).to_be_hidden();checks.append('failed workbook cannot silently rerun old data')
        page.locator('#reset').click();expect(page.locator('#results')).to_be_visible();expect(page.locator('#saving')).to_have_text('-1 to 0');checks.append('reset after rejected import')
        page.locator('#source-order-section summary').click();expect(page.locator('#sourceOrderRows')).to_contain_text('18');expect(page.locator('#sourceOrderRows')).to_contain_text('11');checks.append('source-order reversal diagnostic visible')
        page.locator('#custom summary').first.click();page.locator('#custom details summary').click();xf,o=threshold_fixture();page.locator('#data').fill(json.dumps(xf));
        for key in ['target','budget','recovery']:page.locator('#'+key).fill(str(o[key]))
        page.locator('#release').select_option(str(o['release']));page.locator('#run').click();expect(page.locator('#results')).to_be_visible(timeout=15000);expect(page.locator('#weightRows')).to_contain_text('5/3');page.locator('#weightRatio').fill('1.5');expect(page.locator('#weightRows')).to_contain_text('Strict gain');page.locator('#weightRatio').fill('5/3');expect(page.locator('#weightRows')).to_contain_text('Nonnegative, not strict');page.locator('#weightRatio').fill('2');expect(page.locator('#weightRows')).to_contain_text('Loss possible');checks.append('exact weight threshold below, equal and above 5/3')
        # The synthetic fixture's guaranteed saving is read from its exact result;
        # with E=10, c_C=10 and D=0 the strict price cap equals that saving.
        with page.expect_download() as d:page.locator('#export').click()
        z=json.loads(Path(d.value.path()).read_text())['result']['exact']['saving'][0];assert z>0
        page.locator('#extraCount').fill('10');page.locator('#assayCost').fill('10');page.locator('#developmentCost').fill('0');page.locator('#extraCost').fill('0');expect(page.locator('#costStatus')).to_contain_text('Strictly favorable in all admitted worlds');page.locator('#extraCost').fill(str(z));expect(page.locator('#costStatus')).to_contain_text('No admitted world has positive net cost saving');checks.append('strict cost cap and exact equality boundary')
        page.locator('#reset').click();expect(page.locator('#results')).to_be_visible();page.locator('#sweep').click();expect(page.locator('#sweepResult')).to_be_visible(timeout=30000);assert page.locator('#sweepRows tr').count()==12;checks.append('original sensitivity grid')
        for button,head in [('exportCsv','data_kind'),('exportSweep','setting')]:
            with page.expect_download() as d:page.locator('#'+button).click()
            rows=list(csv.reader(Path(d.value.path()).read_text().splitlines()));assert len(rows)>1 and rows[0][0]==head
        checks.append('summary and sensitivity CSV exports')
        page.locator('#budget').fill('50');expect(page.locator('#results')).to_be_hidden();expect(page.locator('#export')).to_be_disabled();page.locator('#run').click();expect(page.locator('#results')).to_be_visible(timeout=15000);expect(page.locator('#runLabel')).to_contain_text('budget 50%');checks.append('settings invalidate stale output')
        page.locator('#reset').click();expect(page.locator('#results')).to_be_visible();
        # CSV backward compatibility.
        if not page.locator('#custom').evaluate('(el)=>el.open'):page.locator('#custom summary').first.click()
        for button,key in [('chemtemplate','chemfile'),('ordertemplate','orderfile')]:
            with page.expect_download() as d:page.locator('#'+button).click()
            page.locator('#'+key).set_input_files(dict(name=key+'.csv',mimeType='text/csv',buffer=Path(d.value.path()).read_bytes()))
        page.locator('#importCsv').click();expect(page.locator('#results')).to_be_visible(timeout=12000);expect(page.locator('#saving')).to_have_text('-1 to 0');checks.append('legacy CSV workflow remains functional')
        page.locator('#batches-section summary').click();
        with page.expect_download() as d:page.locator('#exportBatches').click()
        assert len(list(csv.reader(Path(d.value.path()).read_text().splitlines())))==4;page.locator('#witness-section summary').click();assert page.locator('#witnesses table').count()==2;checks.append('batch ledgers and endpoint witnesses retained')
        if out:page.emulate_media(media='print');page.pdf(path=str(out/'print_example.pdf'),format='A4',print_background=True);page.emulate_media(media='screen');checks.append('print report rendered')
        mobile=setup({'width':390,'height':844});mobile.set_content(html);expect(mobile.locator('#results')).to_be_visible(timeout=15000);assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert mobile.locator('#xlsxTemplate').is_visible();checks.append('mobile layout without page overflow')
        if out:mobile.screenshot(path=str(out/'mobile_top.png'))
        browser.close()
    assert not errors,errors;assert not requests,requests
    result=dict(status='PASS',checks=checks,count=len(checks),direct_file_mode=file_mode,network_requests=requests,page_errors=errors,workbook_sha256=hashlib.sha256(wb).hexdigest())
    if out:(out/'browser_QA.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
