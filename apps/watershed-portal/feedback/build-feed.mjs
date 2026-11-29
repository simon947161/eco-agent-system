const portal = 'https://climateos-thermal-atlas.minshu.chatgpt.site';
const xml = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export function buildFeed(items) {
  if (!Array.isArray(items) || !items.length) throw Error('Provide at least one public entry');
  const seen = new Set();
  const entries = [...items].sort((a,b)=>Date.parse(b.published)-Date.parse(a.published));
  const body = entries.map(item=>{
    const url = new URL(item.link);
    if (!/^[a-z0-9-]+$/.test(item.id) || seen.has(item.id) || !Number.isFinite(Date.parse(item.published)) ||
        !['site-release','worked-example','reviewed-result','source-check','correction'].includes(item.category) ||
        url.protocol !== 'https:' || !item.title?.trim() || !item.summary?.trim()) throw Error('Invalid or duplicate public entry');
    seen.add(item.id);
    return [
      '<entry>', '<id>'+portal+'/updates.atom#'+item.id+'</id>',
      '<title>'+xml(item.title)+'</title>', '<updated>'+new Date(item.published).toISOString()+'</updated>',
      '<category term="'+xml(item.category)+'"/>','<link href="'+xml(url.href)+'"/>',
      '<summary>'+xml(item.summary)+'</summary>', '</entry>'
    ].join('\n');
  });
  return ['<?xml version="1.0" encoding="UTF-8"?>','<feed xmlns="http://www.w3.org/2005/Atom">',
    '<id>'+portal+'/updates.atom</id>','<title>ClimateOS · 流域公开反馈 / Watershed updates</title>',
    '<author><name>ClimateOS Watershed Commons</name></author>',
    '<link rel="self" type="application/atom+xml" href="'+portal+'/updates.atom"/>',
    '<link rel="alternate" href="'+portal+'/commons/"/>',
    '<updated>'+new Date(entries[0].published).toISOString()+'</updated>', ...body,'</feed>',''].join('\n');
}

// The web page and subscription are built from the same public, reviewed entries.
export function renderUpdates(items) {
  const date = new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Sydney',year:'numeric',month:'2-digit',day:'2-digit'});
  return '<ul class="release-list">' + [...items].sort((a,b)=>Date.parse(b.published)-Date.parse(a.published)).map(item=>{
    const [zh,en=zh]=item.title.split(' · ');
    const [note,noteEn=note]=item.summary.split(' / ');
    return '<li><time datetime="'+xml(item.published)+'">'+date.format(new Date(item.published))+'</time> '+
      '<a href="'+xml(item.link)+'" data-en="'+xml(en)+'">'+xml(zh)+'</a><p data-en="'+xml(noteEn)+'">'+xml(note)+'</p></li>';
  }).join('') + '</ul>';
}
