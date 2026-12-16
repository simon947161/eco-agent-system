// node check.cjs (optional local replay). No dependencies or network.
function verify(html) {
 const script=html.split('<script>')[1].split('</script>')[0];
 let tests=0;
 function ok(test,label){if(!test)throw Error(label);tests++}
 function near(a,b){ok(Math.abs(a-b)<1e-9,'mismatch '+a+' vs '+b)}
 const nodes={}, handlers={},win={};
 function node(id){return nodes[id]??={setAttribute(){},focus(){},addEventListener(k,fn){handlers[k]=fn}}}
 // Minimal stubs only. Does not parse layout, permissions or download events.
 const doc={getElementById:node,documentElement:{},querySelectorAll:()=>[],addEventListener(k,fn){handlers[k]=fn}};
 const api=Function('document','window',script+'\nreturn {compute,encode,deck,refs,show,ranges,position:()=>pos};')(doc,{scrollTo(){},addEventListener(k,f){win[k]=f}});
 const {compute,encode,deck,refs,ranges}=api;
 ok(deck.length===16,'slides');
 deck.forEach(p=>{ok(p.length===7&&p.every(x=>x.trim()),'copy');ok(p[6].split(',').every(k=>refs[k][1].startsWith('https://')),'source')});
 ok(!/<script[^>]+src|<link |<img |fetch\(|XMLHttpRequest|sendBeacon|@import|\burl\(/i.test(html),'remote dependencies');
 const defaults=ranges.map(r=>r[3]), d=compute(defaults);
 near(d.input_kW,100/3);near(d.reject_kW,400/3);near(d.captured_kW,80);near(d.remainder_kW,160/3);
 near(d.uptake_TW,530.504);near(d.air_TW,5.30504);near(d.flux_W_m2,18.4/510.1);near(d.ratio_pct,1840/530.504);
 for(let mask=0;mask<64;mask++){
 const v=ranges.map((r,i)=>r[(mask>>i)&1]),m=compute(v);
 near(m.captured_kW+m.remainder_kW,v[3]+v[3]/v[4]);
 near(m.captured_kW,v[5]?m.reject_kW:0);
 near(m.air_TW,v[1]*510.1*v[2]/100);
 near(m.ratio_pct*m.uptake_TW,v[0]*100);
 }
 ranges.forEach(([min,max],i)=>{for(const x of [min-1,max+1,NaN,Infinity]){let v=defaults.slice(),caught=false;v[i]=x;try{compute(v)}catch(e){caught=e instanceof RangeError}ok(caught,'reject invalid')}})
 ok(JSON.parse(encode(d,'json')).evidence===d.evidence,'JSON');
 let [head,row]=encode(d,'csv').slice(1).split('\r\n');
 ok(head.includes('"captured_kW"')&&head.includes('"assumptions"')&&row.includes(d.evidence)&&row.includes('"80"'),'CSV');
 for(let lang=0;lang<2;lang++){
 const content=node('pages').innerHTML;
 ok(deck.every(p=>content.includes(p[lang])&&content.includes(p[lang+2])&&content.includes(p[lang+4])),'language');
 ok(content.match(/<section /g).length===16&&content.match(/<details>/g).length===16,'drawer count');
 node('language').onclick();
 }
 node('s5').oninput({target:{value:'0'}});
 ok(node('out11').innerHTML.includes('>0 kW<'),'range');
 const key=(key,onInput=false)=>handlers.keydown({key,target:{closest:()=>onInput},preventDefault(){}});
 key('End');node('next').onclick();near(api.position(),15);key('Home');key('ArrowRight',true);near(api.position(),0);
 key('ArrowRight');near(api.position(),1);
 handlers.touchstart({touches:[{clientX:150,clientY:0}],target:{closest:()=>false}});
 handlers.touchend({changedTouches:[{clientX:40,clientY:6}]});near(api.position(),2);
 node('jump').onchange({target:{value:'11'}});near(api.position(),11);
 node("returnLab").onclick();near(api.position(),11);
 return {tests,cornerCases:64,slides:deck.length,defaultResult:d};
}
if(typeof module!=='undefined') console.log(JSON.stringify(verify(require('node:fs').readFileSync(__dirname+'/index.html','utf8')),null,2));
