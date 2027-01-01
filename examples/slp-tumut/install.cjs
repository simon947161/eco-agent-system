// Run against a clean, private Smart Landscape Practice site checkout.
// No network, changes only the Planting entry and a new sibling file.
'use strict'
const marker='<main class="wrap">'
const link='\n<p data-slp-tumut="1"><a href="/planting/tumut.html" target="_blank" rel="noopener noreferrer">Tumut 庭院工作台 · 气候、群落、意境图、水量与维护 ↗</a> · 在新标签页比较整园方案，保留本页输入。</p>'
function entry(html){
 if(html.split(marker).length!==2)throw Error('Expected exactly one Planting main element')
 if(html.includes(marker+link))return html
 if(html.includes('data-slp-tumut')||html.includes('tumut.html'))throw Error('Existing garden entry needs review')
 return html.replace(marker,marker+link)
}
function install(root,write){
 const fs=require('node:fs'),path=require('node:path')
 if(!root)throw Error('Specify a clean site checkout')
 const base=fs.realpathSync(root)
 const file=rel=>path.join(base,rel)
 const read=name=>fs.readFileSync(name,'utf8')
 for(const rel of ['client','client/planting','client/planting/index.html','.openai/hosting.json','plant-check.cjs','scripts/build.cjs']){
  if(fs.realpathSync(file(rel))!==file(rel))throw Error('Unexpected symlink: '+rel)
 }
 const index=file('client/planting/index.html'),target=file('client/planting/tumut.html')
 const html=read(index),next=entry(html)
 const app=read(path.join(__dirname,'tumut.html'))
 if(!app.includes(read(path.join(__dirname,'tumut.js'))))throw Error('Stale core, abort')
 const exists=fs.existsSync(target)
 if(exists&&(fs.realpathSync(target)!==target||read(target)!==app))throw Error('Refusing to overwrite another file')
 if(!write)return {action:'check',insert:next!==html,create:!exists}
 if(!exists)fs.writeFileSync(target,app,{flag:'wx'})
 if(next!==html){
   const temp=index+'.slp-new'
   fs.writeFileSync(temp,next,{flag:'wx',mode:fs.statSync(index).mode})
   if(read(index)!==html)throw Error('Index changed during install')
   fs.renameSync(temp,index)
 }
 return {action:'install',insert:next!==html,create:!exists}
}
function test(){
 const a='<html>'+marker+'<article id="old">test</article></main></html>'
 const b=entry(a)
 if(b===a||entry(b)!==b||b.replace(link,'')!==a)throw Error('Unsafe replacement')
 for(const s of ['bad',a+a,a+'tumut.html',a+'data-slp-tumut']){
  let refused=false
  try{entry(s)}catch{refused=true}
  if(!refused)throw Error('Expected rejection')
 }
 return 'Entry insertion checks passed'
}
if(require.main===module){
 const [mode,root]=process.argv.slice(2)
 if(mode==='--self-test')console.log(test())
 else if(mode==='--check'||mode==='--apply')console.log(install(root,mode==='--apply'))
 else throw Error('Use --self-test, --check <checkout> or --apply <checkout>')
}
module.exports={entry,install,test}
