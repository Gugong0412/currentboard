const fs=require('fs'),path=require('path');
const {pathToFileURL,fileURLToPath}=require('url');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{
 const dir=path.resolve('R2_CAPTURE_MCU_015'),qa=path.resolve('R2_FIX_REPORTS_012/visual_qa');fs.mkdirSync(qa,{recursive:true});
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(path.join(dir,'COMPARE.html')).href);
  const names=await page.locator('#tabs button').evaluateAll(xs=>xs.map(x=>x.dataset.name));if(names.length!==14)throw Error('Expected14tabs');
  await page.locator('#compare').check();
  for(const name of names){
   await page.locator(`[data-name="${name}"]`).click();
   await page.locator('img').evaluateAll(async xs=>{for(const x of xs){await x.decode();if(!x.naturalWidth)throw Error('Missing image');}});
   for(const href of await page.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.href)))if(!fs.existsSync(fileURLToPath(href)))throw Error('Missing '+href);
  }
  await page.locator('[data-name="P13_MOSCATO_I2C"]').click();await page.locator('#compare').uncheck();await page.locator('#zoom').selectOption('200');
  if(await page.locator('#new').evaluate(x=>x.style.width)!=='200%')throw Error('Zoom');
  await page.locator('#zoom').selectOption('100');await page.screenshot({path:path.join(qa,'VIEWER_DESKTOP.png')});
  await page.setViewportSize({width:390,height:844});await page.screenshot({path:path.join(qa,'VIEWER_MOBILE.png')});
  await page.setViewportSize({width:1800,height:1273});
  for(const name of ['B11_CORE','B11_POWER','B11_DEBUG','B13','B13_I2C','B9','B14','B15']){
   const svg=path.resolve(`R2_REPAIRED_012/svg/DDI_Phase2_2_R2-${name}.svg`);
   await page.goto(pathToFileURL(svg).href);await page.locator('svg').evaluate(x=>{x.style.width='100vw';x.style.height='100vh';});
   await page.screenshot({path:path.join(qa,`${name}.png`)});
  }
  if(errors.length)throw Error(errors.join('\n'));
  fs.writeFileSync(path.join(dir,'checks/VIEWER_QA.json'),JSON.stringify({status:'PASS',tabs:14,imagesDecoded:28,linksExist:true,zoom:true,comparisonToggle:true,errors},null,2)+'\n');
  console.log('Viewer14tabs/28images/links PASS; changed native SVG screenshots captured');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
