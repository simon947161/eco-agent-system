"""Run R0 UI checks with R1 inputs and additional controls. No R0 writes."""
import tempfile,zipfile,sys,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as t:
    fo=Path(t)
    with zipfile.ZipFile(base/'CSC-ATLAS-001_Globe_Bilingual.zip') as z:
        assert z.testzip() is None
        z.extractall(fo/'globe')
    for name in ('adapter.js','claim_registry.csv'):
        shutil.copy(base.parent/name,fo/name)
    code=(base.parent/'test_review.py').read_text()
    code=code.replace('8 direct 8 indexed','16 direct across R0/R1').replace('==8 and','==16 and').replace('==15','==22').replace('on.edges.length,15','on.edges.length,22').replace('15 hypothesis','22 hypothesis')
    code=code.replace("E=R/'evidence'",'E=Path('+repr(str(base/'evidence'))+')')
    code=code.replace("page.set_content((G/'index.html').read_text(),wait_until='load');",'''page.set_default_timeout(4500)
            try:
                page.goto((G/'index.html').as_uri(),wait_until='load')
                results.append(dict(test=tag+' file://',status='PASS'))
            except Exception as err:
                results.append(dict(test=tag+' file://',status='NOT_RUN',error=str(err).replace(str(G),'EXTRACTED')))
                page.goto('about:blank')
                page.set_content((G/'index.html').read_text(),wait_until='load')
            ''')
    code=code.replace("page.screenshot(path=str(E/(tag+'-en.png')),full_page=False)", """page.screenshot(path=str(E/(tag+'-en.jpg')),type='jpeg',quality=76,full_page=False)
            page.locator('#scope').select_option('other')
            check(tag+' non-AU direction count',lambda:expect(page.locator('#paths button').count()==7))
            check(tag+' no AU endpoint',lambda:expect(page.locator('[data-id=au]').count()==0))
            page.locator('[data-edge=r1-jp-id]').click()
            check(tag+' demand evidence',lambda:expect('id-demand' in page.locator('#detail details[open]').inner_text()))
            page.locator('#lang').click()
            page.locator('[data-edge=r1-jp-id]').click()
            check(tag+' Chinese demand detail',lambda:expect('雅加达' in page.locator('#detail details[open]').inner_text()))
            page.evaluate('window.scrollTo(0,0)')
            page.wait_for_timeout(250)
            page.screenshot(path=str(E/(tag+'-zh.jpg')),type='jpeg',quality=76,full_page=False)
            with page.expect_download() as dl:page.locator('#snapshot').click()
            check(tag+' PNG',lambda:expect(Path(dl.value.path()).read_bytes().startswith(bytes.fromhex('89504E47'))))
            page.locator('[data-case=uk]').click()
            check(tag+' scenario and AU mode',lambda:expect('46.56' in page.locator('#detail').inner_text() and page.locator('#paths button').count()==15))
            page.locator('#scope').select_option('all')
            page.locator('#lang').click()""")
    code=code.replace("page.screenshot(path=str(E/(tag+'-zh.png')),full_page=False)","page.wait_for_timeout(100)")
    code=code.replace("Chromium via Playwright; HTML loaded via set_content in offline context; file:// navigation BLOCKED_BY_ADMINISTRATOR (first-file-navigation-tests.json)","Chromium offline, file:// status per viewport then fallback set_content if blocked")
    code=code.replace('NOT_RUN: PR217/220 not in main; no local git access','See separate test_upstream.cjs. Full host regression BLOCKED.')
    exec(compile(code,'R1_browser','exec'),{'__file__':str(fo/'test_globe.py')})
