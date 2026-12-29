const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();const d=__dirname;
let p=await b.newPage({viewport:{width:1000,height:1240}});await p.goto('file://'+d+'/cotizador.html');await p.waitForTimeout(400);await p.screenshot({path:d+'/cotizador.png'});
p=await b.newPage({viewport:{width:900,height:400}});for(const c of ['white','black']){const s=fs.readFileSync(d+'/../../marca/logo/de-horizontal-'+c+'.svg','utf8').replace(/<metadata[\s\S]*?<\/metadata>/,'');
await p.setContent('<style>body{margin:0;background:transparent}svg{width:900px;height:auto;display:block}</style>'+s.slice(s.indexOf('<svg')));await (await p.$('svg')).screenshot({path:d+'/logo-'+c+'.png',omitBackground:true})}await b.close()})()
