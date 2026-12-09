const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{
 const dir=path.resolve(__dirname,'../../R2_CAPTURE_CONSOLIDATED_005');
 const pages=JSON.parse(fs.readFileSync(path.join(dir,'checks/VIEWER_PAGES.json'),'utf8'));
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1500,height:1100}});const errors=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('requestfailed',r=>errors.push(r.url()+': '+r.failure().errorText));
 await page.goto(pathToFileURL(path.join(dir,'COMPARE.html')).href);
 if(await page.locator('#tabs button').count()!==13)throw Error('Expected 13 page tabs');
 let focusCount=0,originalCount=0;
 for(const p of pages){
  await page.locator(`[data-page="${p.name}"]`).click();
  if((await page.locator('#drawing').getAttribute('href'))!==`reference/converted/${p.name}.svg`)throw Error('Wrong page SVG');
  for(let i=0;i<p.modules.length;i++){
   await page.selectOption('#focus',String(i));focusCount++;
   if((await page.locator('#viewport').getAttribute('viewBox'))!==p.modules[i].box.join(' '))throw Error('Wrong focus box');
  }
  for(const original of p.originals){
   await page.selectOption('#original',original);
   await page.locator('#old').evaluate(img=>img.decode());originalCount++;
  }
 }
 await page.locator('[data-page="P04_VDDI_GROUP"]').click();
 await page.selectOption('#focus','0');await page.selectOption('#zoom','150');
 await page.check('#compare');
 if(!await page.locator('#old-panel').isVisible())throw Error('Compare panel hidden');
 await page.uncheck('#compare');await page.selectOption('#zoom','100');
 await page.screenshot({path:path.join(dir,'reference/qa/VIEWER_DESKTOP.png')});
 await page.setViewportSize({width:430,height:900});
 await page.locator('[data-page="P05_VCI"]').click();
 await page.screenshot({path:path.join(dir,'reference/qa/VIEWER_MOBILE.png')});
 await page.waitForLoadState('networkidle');
 if(errors.length)throw Error(errors.join('\n'));
 const result={status:'PASS',tabs:13,module_focus_choices:focusCount,original_pages:originalCount,comparison_toggle:true,zoom:true,desktop_and_mobile_screenshots:true,errors};
 fs.writeFileSync(path.join(dir,'checks/VIEWER_QA.json'),JSON.stringify(result,null,2));
 console.log(JSON.stringify(result));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
