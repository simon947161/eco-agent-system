assert(q('.sb-tabs')&&q('.sb-tools')&&!q('dialog[open]'),'daylight default')
if(mode!=='baseline'){
 await until(()=>win.orbitContext?.opts.snapshotLight,'sample')
 const orb=q('#orbitOpen')
 assert(orb?.getBoundingClientRect().right<=win.innerWidth,'orbit entry')
 if(mode!=='daylight'){
  await click('.sb-tabs button:nth-child(3)')
  for(let i=1;i<=3;i++){
   assert(q('.sb-quiz .sb-kicker').textContent.includes(i+' / 3'),'question '+i)
   await click('.sb-options button')
   assert(!!q('.sb-answer p')?.textContent,'explanation '+i)
   if(i<3)await click('.sb-answer button:last-child')
  }
  const text=q('.sb-quiz').innerText,orig=win.orbitContext.opts
  assert(q('.sb-answer strong').textContent.includes('/ 3'),'quiz complete')
  if(mode!=='quiz'){
   await click('#orbitOpen')
   const child=q('#orbitView iframe').contentWindow
   await until(()=>child.document.body?.dataset.ready==='yes','gl')
   const get=k=>child.document.getElementById(k)
   assert(q('#orbitView').open&&get('time').disabled&&+get('time').value===Math.floor(orig.utc/60000)%1440,'fixed time')
   const cam=child.camera()
   assert(cam.lon===orig.lon&&cam.lat===orig.lat&&cam.zoom===orig.zoom&&cam.grid===orig.grid,'camera transfer')
   assert(get('sky').width>0&&!get('err').textContent,'WebGL canvas')
   if(mode==='orbit'){
    await wait(1200)
    assert(get('clock').textContent.includes('UTC')&&get('play').textContent&&get('time').getBoundingClientRect().bottom<child.innerHeight,'timeline')
   }
   if(mode==='roundtrip'){
    get('sky').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'}))
    get('sky').dispatchEvent(new WheelEvent('wheel',{deltaY:-70}))
    get('grid').click()
    const moved=child.camera()
    assert(moved.lon!==cam.lon&&moved.zoom>cam.zoom&&cam.grid!==moved.grid,'orbit controls')
    get('back').click()
    await until(()=>!q('#orbitView').open&&d.activeElement===q('#orbitOpen'),'focus '+d.activeElement.tagName)
    assert(!q('#orbitView').open&&d.activeElement===q('#orbitOpen'),'focus')
    assert(text===q('.sb-quiz').innerText,'quiz state')
    const after=win.orbitContext.opts
    assert(after.lon===moved.lon&&after.lat===moved.lat&&after.zoom===moved.zoom&&after.grid===moved.grid&&orig.utc===after.utc,'camera return')
    await click('.sb-tabs button:first-child')
    assert(q('.sb-tabs button').getAttribute('aria-pressed')==='true','original navigation')
    await click('.sb-back')
    await until(()=>q('main header #orbitOpen')&&win.orbitContext?.opts.r3Time,'free view')
    const start=win.orbitContext.opts.utc
    await click('#orbitOpen')
    await until(()=>child.document.body?.dataset.ready==='yes','second entry')
    assert(!get('time').disabled,'scrub enabled')
    get('time').value=730;get('time').dispatchEvent(new Event('input'))
    get('back').click()
    await wait(400)
    assert(Math.floor(win.orbitContext.opts.utc/60000)%1440===730,'scrub return')
   }
  }
 }
}
