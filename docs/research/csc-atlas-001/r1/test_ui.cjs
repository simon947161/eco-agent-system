// Node logic harness only. It does not validate browser rendering or downloads.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(process.argv[2]+'/index.html','utf8');
const data=JSON.parse(fs.readFileSync(process.argv[2]+'/data.json'));
const src=html.split('<script>')[1].split('</script>')[0];
for(let width of [1440,390]){
 let calls=0,files=[],els={};
 const ctx=new Proxy({createRadialGradient:()=>({addColorStop(){}})},{get:(o,k)=>o[k]||(()=>calls++)});
 const element=()=>({setAttribute(){},querySelectorAll:()=>[],scrollIntoView(){},clientWidth:width,clientHeight:400,getContext:()=>ctx,click(){},setPointerCapture(){}});
 const document={getElementById:id=>els[id]??=element(),documentElement:{},createElement:element};
 const box=vm.createContext({document,devicePixelRatio:1,matchMedia:()=>({matches:true}),requestAnimationFrame(){},Blob,URL:{createObjectURL:b=>files.push(b)},setTimeout(){}});
 const run=code=>vm.runInContext(code,box);
 run(src);
 assert.deepEqual(JSON.parse(run('JSON.stringify(data)')),data);
 assert.equal(run('spin'),false);
 for(let [mode,count] of [['all',22],['au',15],['other',7]]){
   els.scope.onchange({target:{value:mode}});
   run('render(100)');
   assert.equal(run('graph().length'),count);
   if(mode==='other')assert.ok(!els.nodes.innerHTML.includes('data-id="au"'));
   els.jsonExport.onclick();els.csvExport.onclick();
   assert.ok(files.at(-1).size>500);
 }
 els.lang.onclick();
 run("select('jp',true)");
 assert.ok(els.detail.innerHTML.includes('雅加达'));
 assert.ok(els.detail.innerHTML.includes('24.6'));
 els.scope.onchange({target:{value:'all'}});
 els.evidence.onchange({target:{value:'PRIMARY_VERIFIED'}});
 assert.equal(run('data.nodes.filter(vis).length'),4);
 els.plus.onclick();assert.ok(run('zoom>1'));
 els.globe.onkeydown({key:'ArrowRight',preventDefault(){}});
 assert.equal(run('lon'),159.21);
 assert.ok(calls>100);
 console.log(width,'mock DOM and canvas PASS, embedded data equality, graph 22/15/7, bilingual demand, filters, keyboard, zoom, 6 export blobs. Browser not tested.');
}
