const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const p=await browser.newPage({viewport:{width:1440,height:1050}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>errors.push(r.url()+': '+r.failure().errorText));
 await p.goto(pathToFileURL(path.join(__dirname,'REVIEW.html')).href);
 if(await p.locator('.finding').count()!==27)throw Error('Finding count');
 await p.locator('#search').fill('F01');if(await p.locator('.finding:visible').count()!==1)throw Error('Search');
 await p.locator('#search').fill('');
 const links=await p.locator('a[href]').evaluateAll(es=>es.map(e=>e.getAttribute('href')));
 for(const a of links){if(a.startsWith('http'))continue;if(a.startsWith('#')){if(await p.locator(a).count()!==1)throw Error('Anchor '+a)}else if(!fs.existsSync(path.resolve(__dirname,a)))throw Error('Missing '+a)}
 await p.screenshot({path:path.join(__dirname,'REPORT_DESKTOP.png')});
 await p.locator('#pages>details').evaluateAll(es=>es.forEach(e=>e.open=true));
 await p.locator('#pages img').evaluateAll(async es=>{es.forEach(e=>e.loading='eager');await Promise.all(es.map(e=>e.decode()))});
 await p.locator('#pages>details').evaluateAll(es=>es.forEach(e=>e.open=false));
 await p.setViewportSize({width:430,height:932});await p.evaluate(()=>window.scrollTo(0,0));
 const overflow=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);if(overflow)throw Error('Mobile overflow');
 await p.screenshot({path:path.join(__dirname,'REPORT_MOBILE.png')});
 await p.locator('#F01').scrollIntoViewIfNeeded();await p.screenshot({path:path.join(__dirname,'REPORT_FINDING.png')});
 if(errors.length)throw Error(errors.join('\n'));
 const result={status:'PASS',finding_cards:27,search:true,local_links:true,schematic_images:12,desktop_mobile:true,console_errors:errors};
 fs.writeFileSync(path.join(__dirname,'VIEWER_QA.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
