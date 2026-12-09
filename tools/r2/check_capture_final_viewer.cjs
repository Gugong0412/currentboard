const fs = require('fs');
const path = require('path');
const {pathToFileURL, fileURLToPath} = require('url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
(async () => {
  const dir = path.resolve('R2_CAPTURE_FINAL_008');
  const browser = await chromium.launch({headless:true, channel:'msedge'});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];
    page.on('pageerror', e=>errors.push(e.message));
    await page.goto(pathToFileURL(path.join(dir,'COMPARE.html')).href);
    const names=await page.locator('#tabs button').evaluateAll(xs=>xs.map(x=>x.dataset.name));
    if(names.length!==13) throw Error('Expected 13 tabs');
    await page.locator('#compare').check();
    for(const name of names){
      await page.locator(`[data-name="${name}"]`).click();
      await page.locator('img').evaluateAll(async xs=>{for(const x of xs){x.loading='eager';await x.decode();if(!x.naturalWidth)throw Error('Missing image');}});
      const links=await page.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.href));
      for(const href of links) if(!fs.existsSync(fileURLToPath(href)))throw Error('Missing '+href);
    }
    await page.locator('[data-name="P01_INPUT_AUX"]').click();
    await page.locator('#zoom').selectOption('200');
    if(await page.locator('#new').evaluate(x=>x.style.width)!=='200%')throw Error('Zoom failed');
    await page.locator('#zoom').selectOption('100');
    await page.screenshot({path:path.join(dir,'reference/qa/VIEWER_DESKTOP.png')});
    await page.setViewportSize({width:390,height:844});
    await page.screenshot({path:path.join(dir,'reference/qa/VIEWER_MOBILE.png')});
    await page.locator('#compare').uncheck();
    if(await page.locator('#oldpanel').isVisible())throw Error('Toggle failed');
    if(errors.length)throw Error(errors.join('\n'));
    const result={status:'PASS',pages:names,imagesDecoded:26,linksExist:true,comparisonToggle:true,zoom:true,javascriptErrors:errors};
    fs.writeFileSync(path.join(dir,'checks/VIEWER_QA.json'),JSON.stringify(result,null,2)+'\n');
    console.log(JSON.stringify(result));
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
