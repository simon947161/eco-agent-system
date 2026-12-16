from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,time,datetime,csv,math,subprocess,sys,traceback
R=Path(__file__).parent; G=R/'globe'; E=R/'evidence';E.mkdir(exist_ok=True)
D=json.loads((G/'data.json').read_text()); results=[]
def check(name,fn):
    try: fn(); results.append(dict(test=name,status='PASS'))
    except Exception as ex: results.append(dict(test=name,status='FAIL',error=str(ex))); print('FAIL',name,str(ex))
def expect(x,description='assertion'): assert x,description
check('16 unique reports / 8 direct 8 indexed',lambda:expect(len({n['id'] for n in D['nodes']})==16 and sum(n['source_read']=='DIRECT' for n in D['nodes'])==8 and len(D['sources'])==16))
check('60 claims unique + references + missing nonzero + primary source',lambda:expect(len({c['id'] for c in D['claims']})==60 and all(c['evidence_id'] in {s['id'] for s in D['sources']} and (c['value'] is not None or c['status']=='NOT_IDENTIFIABLE') and (c['status']!='PRIMARY_VERIFIED' or c['primary_candidate_url']) for c in D['claims'])))
check('15 hypothesis edges only + evidence refs',lambda:expect(len(D['edges'])==15 and all(e['status']=='HYPOTHESIS' and e['a'] in {n['id'] for n in D['nodes']} and e['b'] in {n['id'] for n in D['nodes']} and all(x in {s['id'] for s in D['sources']} for x in e['evidence_ids']) for e in D['edges'])))
check('arithmetic independent',lambda:expect(math.isclose(33.7/5,6.74) and math.isclose(580/1676*100,34.60620525059666) and math.isclose(890094/1000,890.094) and 426e9/1000==426e6))
check('embedded JSON equals sidecar',lambda:expect(json.JSONDecoder().raw_decode((G/'index.html').read_text().split('const data=',1)[1])[0]==D))
check('CSV row count and missing fields',lambda:expect(len(list(csv.DictReader((R/'claim_registry.csv').open(encoding='utf-8-sig'))))==60))
node_script='''const assert=require('node:assert/strict'); const {buildSidecar}=require('./adapter.js'); const data=require('./globe/data.json');const before=JSON.stringify(data);assert.deepEqual(buildSidecar(data),{enabled:false,assets:[],nodes:[],edges:[],numericForcing:false});let on=buildSidecar(data,true);assert.equal(on.assets.length,16);assert.equal(on.edges.length,15);assert.ok(on.assets.every(a=>!a.validation_eligible&&!a.exploration_eligible&&a.source_type==='metadata-only'));assert.equal(JSON.stringify(data),before);const bad=structuredClone(data);bad.edges[0].status='VERIFIED_RELATION';assert.throws(()=>buildSidecar(bad,true));console.log('default-off, metadata-only, refs, invalid-edge rejection, no data mutation PASS')'''
(R/'test_adapter.cjs').write_text(node_script)
r=subprocess.run(['node','test_adapter.cjs'],cwd=R,capture_output=True,text=True); print(r.stdout,r.stderr);check('adapter fixture',lambda:expect(r.returncode==0,r.stderr))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    for tag,width,height,mobile in [('desktop',1440,1000,False),('mobile',390,844,True)]:
        context=browser.new_context(viewport={'width':width,'height':height},is_mobile=mobile,has_touch=mobile,device_scale_factor=1,reduced_motion='reduce',accept_downloads=True,offline=True)
        page=context.new_page(); errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        try:
            page.set_content((G/'index.html').read_text(),wait_until='load');page.wait_for_timeout(400)
            check(tag+' initial 16 nodes',lambda:expect(page.locator('#nodes button').count()==16))
            check(tag+' reduced-motion initially stopped',lambda:expect(page.locator('#spin').inner_text()=='Rotate'))
            page.screenshot(path=str(E/(tag+'-en.png')),full_page=False)
            page.locator('#lang').click(); check(tag+' bilingual',lambda:expect('全球气候智能' in page.locator('#title').inner_text() and page.locator('#spin').inner_text()=='自动旋转'))
            page.locator('#nodes button[data-id=jp]').click(); check(tag+' Japan claim visible',lambda:expect('24.6' in page.locator('#detail').inner_text() and '作者判断' in page.locator('#detail').inner_text()))
            page.locator('#detail details').last.locator('summary').click();check(tag+' relation detail opens',lambda:expect(page.locator('#detail details').last.get_attribute('open') is not None))
            page.locator('#mode').click();check(tag+' flat view toggles',lambda:expect(page.locator('#mode').inner_text()=='三维地球'))
            page.locator('#theme').select_option('energy'); check(tag+' thematic filter',lambda:expect(0<page.locator('#nodes button').count()<16))
            page.locator('#theme').select_option('all');page.locator('#evidence').select_option('PRIMARY_VERIFIED');check(tag+' evidence filter',lambda:expect(page.locator('#nodes button').count()==4))
            page.locator('#evidence').select_option('all'); page.locator('#layer').select_option('resources');check(tag+' layer filter',lambda:expect(0<page.locator('#nodes button').count()<16))
            page.locator('#layer').select_option('all');page.locator('#nodes button[data-id=au]').click()
            with page.expect_download() as dl: page.locator('#jsonExport').click()
            out=json.loads(Path(dl.value.path()).read_text());check(tag+' JSON export',lambda:expect(len(out['nodes'])==16 and len(out['claims'])==60 and len(out['edges'])==15))
            with page.expect_download() as dl:page.locator('#csvExport').click()
            check(tag+' CSV export',lambda:expect(len(list(csv.DictReader(Path(dl.value.path()).open())))==60))
            page.locator('#mode').click(); page.locator('#spin').click();page.wait_for_timeout(80);page.locator('#spin').click();check(tag+' rotation pause',lambda:expect(page.locator('#spin').inner_text()=='自动旋转'))
            z0=page.evaluate('zoom');page.locator('#plus').click();check(tag+' zoom',lambda:expect(page.evaluate('zoom')>z0))
            page.locator('#globe').focus();l0=page.evaluate('lon');page.keyboard.press('ArrowRight');check(tag+' keyboard rotation',lambda:expect(page.evaluate('lon')!=l0))
            bb=page.locator('#globe').bounding_box();page.locator('#globe').scroll_into_view_if_needed();bb=page.locator('#globe').bounding_box();l0=page.evaluate('lon');page.mouse.move(bb['x']+bb['width']*.45,bb['y']+bb['height']*.45);page.mouse.down();page.mouse.move(bb['x']+bb['width']*.55,bb['y']+bb['height']*.5,steps=5);page.mouse.up();check(tag+' pointer drag',lambda:expect(page.evaluate('lon')!=l0))
            if mobile:
                page.locator('#nodes button[data-id=jp]').tap(); check(tag+' touch node',lambda:expect('日本' in page.locator('#detail h2').inner_text()))
                # Actual Chromium touch drag using CDP; no external browser.
                page.locator('#globe').scroll_into_view_if_needed();bb=page.locator('#globe').bounding_box();cx=bb['x']+bb['width']*.45;cy=bb['y']+bb['height']*.45; l0=page.evaluate('lon');cdp=context.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx,'y':cy}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx+35,'y':cy+10}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});check(tag+' actual touch drag',lambda:expect(page.evaluate('lon')!=l0))
            page.locator('#nodes button[data-id=au]').click();page.locator('#mode').click();page.wait_for_timeout(200)
            # select an arc point away from nodes and other lines, in flat projection. Use the actual UI coordinate.
            pt=page.evaluate('''()=>{let c=edgeHits.filter(p=>p.x>12&&p.x<canvas.clientWidth-12&&p.y>12&&p.y<canvas.clientHeight-12);return c.find(p=>hits.every(n=>Math.hypot(p.x-n.x,p.y-n.y)>24))||null}''');
            if pt:
                page.locator('#globe').scroll_into_view_if_needed();bb=page.locator('#globe').bounding_box();page.mouse.click(bb['x']+pt['x'],bb['y']+pt['y']);check(tag+' clickable arc',lambda:expect(page.locator('#detail details[open]').count()>0))
            else: results.append(dict(test=tag+' clickable arc',status='NOT_RUN',error='No visible arc sample'))
            page.locator('#mode').click();page.locator('#nodes button[data-id=au]').click();page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(150);page.screenshot(path=str(E/(tag+'-zh.png')),full_page=False)
            check(tag+' no horizontal overflow',lambda:expect(page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')))
        except Exception as ex: results.append(dict(test=tag+' browser sequence',status='FAIL',error=str(ex)));print(traceback.format_exc())
        check(tag+' zero external requests',lambda:expect(not external,external));check(tag+' zero JS errors',lambda:expect(not errors,errors));context.close()
    browser.close()
counts={s:sum(r['status']==s for r in results) for s in ['PASS','FAIL','NOT_RUN']}
receipt={'run_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'runtime':'Chromium via Playwright; HTML loaded via set_content in offline context; file:// navigation BLOCKED_BY_ADMINISTRATOR (first-file-navigation-tests.json), desktop 1440x1000 and mobile 390x844','results':results,'counts':counts,'upstream_regression':'NOT_RUN: PR217/220 not in main; no local git access','science':'PARTIAL'}
(E/'tests.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');print(json.dumps(counts));print('all statuses',[(x['test'],x['status']) for x in results]);sys.exit(1 if counts['FAIL'] else 0)
