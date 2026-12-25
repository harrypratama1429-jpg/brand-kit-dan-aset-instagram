const {chromium}=require('playwright');
(async()=>{const dir=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:2000},deviceScaleFactor:1});
await p.goto('file://'+dir+'/compose.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(const id of ['a','b','c']){await p.locator('#'+id).screenshot({path:dir+'/out_'+id+'.png'});}
await b.close();})();
