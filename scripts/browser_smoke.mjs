import assert from 'node:assert/strict';
const {chromium}=await import(process.env.PLAYWRIGHT_MODULE??'playwright');
const root=process.env.EQ_ORIGIN??'http://127.0.0.1:18943';
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(root))throw Error('loopback only');
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_EXECUTABLE,args:['--no-sandbox','--disable-background-networking','--disable-sync']});
try{
 for(const width of [1280,390]){
  const p=await b.newPage({viewport:{width,height:900},acceptDownloads:true});
  const off=[],err=[];
  p.on('request',r=>{if(!r.url().startsWith(root+'/')&&!r.url().startsWith('blob:'))off.push(r.url());});p.on('pageerror',e=>err.push(String(e)));
  await p.goto(root);
  await p.getByRole('tab',{name:/Identity/}).focus();
  await p.keyboard.press('ArrowDown');
  assert.equal(await p.getByRole('tab',{name:/Transformation/}).getAttribute('aria-selected'),'true');
  await p.getByRole('tab',{name:/Verification/}).click();
  const dl=p.waitForEvent('download');await p.getByRole('button',{name:'Export known PEC',exact:true}).click();
  const chunks=[];for await(const piece of await (await dl).createReadStream())chunks.push(piece);
  const bytes=Buffer.concat(chunks);
  await p.getByLabel('Import known PEC').setInputFiles({name:'sample.pec.json',mimeType:'application/json',buffer:bytes});
  await p.getByRole('status').filter({hasText:/Known PEC bytes matched/}).waitFor();
  await p.getByLabel('Import known PEC').setInputFiles({name:'bad.pec.json',mimeType:'application/json',buffer:Buffer.from('{}')});
  await p.getByRole('status').filter({hasText:/No proof was inferred/}).waitFor();
  await p.getByLabel('Exact fixture').selectOption('2');
  await p.getByText('UNKNOWN preserved').waitFor();
  assert.deepEqual(off,[]);assert.deepEqual(err,[]);
  assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth+1));
  if(process.env.EQ_SCREENSHOT_DIR)await p.screenshot({path:process.env.EQ_SCREENSHOT_DIR+'/observatory-'+width+'.png'});
  await p.close();
 }
 console.log('PASS actual Chromium: desktop/mobile width, keyboard tabs, PEC export/import, malformed refusal, UNKNOWN, no off-origin requests');
}finally{await b.close();}
