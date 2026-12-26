const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out='output/long', timeline=[];
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const page=await browser.newPage({viewport:{width:1600,height:900}});
 const cdp=await page.context().newCDPSession(page);
 let frames=0, start=Date.now(), events=[];
 cdp.on('Page.screencastFrame',async ({data,sessionId})=>{
    await cdp.send('Page.screencastFrameAck',{sessionId}).catch(()=>{});
    const stamp=Date.now()-start;
    if(stamp-(events.at(-1)?.stamp||-200)<140) return;
    const filename='live'+(frames++)+'.jpg';
    fs.writeFileSync(path.join(out,filename),Buffer.from(data,'base64'));
    events.push({stamp,filename});
 });
 const text=(s)=>page.getByText(s,{exact:true}).first();
 const click=async(s)=>{await text(s).click();await page.waitForTimeout(450)};
 const wait=async(s)=>page.getByText(s,{exact:false}).first().waitFor({timeout:60000});
 const scroll=async s=>{await text(s).evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));await page.waitForTimeout(450)};
 const top=async()=>{await page.locator('[data-testid="stMain"]').evaluate(el=>el.scrollTop=0);await page.waitForTimeout(350)};
 const select=async(n,name)=>{await page.getByRole('combobox').nth(n).click();await page.getByRole('option',{name,exact:true}).click();await page.waitForTimeout(650)};
 async function shot(name,sec,caption){
    await page.waitForTimeout(450);
    const body=await page.locator("body").innerText();
    if(/Traceback|StreamlitAPIException|TypeError|Failed stage|ValueError|AttributeError/.test(body))throw Error(body.slice(-900));
    const file=name+'.png';
    await page.screenshot({path:path.join(out,file)});
    timeline.push({name,file,sec,caption,stamp:Date.now()-start});
    console.log(name,frames);
    fs.writeFileSync(path.join(out,'timeline.json'),JSON.stringify({timeline,events}));
 }
 try{
  page.setDefaultTimeout(10000);
  await page.goto('http://127.0.0.1:8518');await wait("Save reply payment citation");
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:90,maxWidth:1600,maxHeight:900,everyNthFrame:1});
 const snap=async(t,name,caption)=>shot(name,t,caption);
 const esc=async()=>{await page.keyboard.press("Escape");await page.waitForTimeout(400)};
 const go=async s=>{await click(s);await top()};
 const search=async()=>{await page.getByRole('button',{name:'Search',exact:true}).click();await wait('Ranked passages');await page.waitForTimeout(500)};
 await snap(0,'intro','Vaidh and the payment dispute');
 await snap(45,'client','Overview');
 await go('Sources');await select(1,'controlled_ocr_en_scan.pdf');
 await snap(68,'english','Native text and OCR');
 await select(1,'controlled_ocr_hi_scan.pdf');await snap(84,'hindi','Hindi OCR');
 await click('Linked details');await snap(91,'linked','Linked details');
 const btn=page.getByRole('button',{name:/80,000|480,000/}).first();
 if(await btn.count()){await btn.click();await wait('Source evidence');await snap(100,'proof','Exact evidence');await esc()}else await snap(100,'details','Amounts');
 await go('Client review');await snap(132,'compare','Compare the two accounts');
 await click('INR 480,000');await wait('Source evidence');await snap(160,'reply','Inspect the source');
 await esc();await click('Save reply payment citation');await snap(172,'save','Save v1');
 await click('Corrected · v2');await wait('30 March 2026');await snap(183,'correct','Correct the date');
 await click('Open saved citation · response_v1.pdf');await wait('Superseded');await snap(197,'old','Reopen v1');
 await esc();await scroll('Open matter-a-response · v1');await snap(215,'checks','Compare C03 and C04');
 await go('Research');await select(1,'Client A petition');await snap(230,'petition','Research the disputed certificate');
 await search();await scroll('Answer from the record');await snap(245,'answer','Read the extracted passages');
 const first=page.locator('[data-testid=stMain] button').filter({hasText:/ vs | v\. | vs\. /i}).first();
 if(await first.count()){await first.click();await wait('Public source');await snap(255,'source','Trace a quotation');await esc()}
 await top();await select(1,'Q01');await search();
 for(const [s,t] of [['Sparse',268],['Dense',281],['Hybrid',300]]){await click(s);await scroll('Result order');await snap(t,s,s+' search')}
 await top();await click('Follow source links');await search();await wait('Examined paths');await scroll('Retrieved passage');await snap(317,'paths','Follow a citation');
 await page.getByText(/Link evidence .*sc-2438a5933b0f5db1/).nth(1).click();await wait('Public source');await snap(331,'link','Saw Pipes and Fateh Chand');await esc();
 await go('Evaluation');await wait('Graph off and on');await scroll('Graph off and on');await snap(360,'graph','Graph results');
 await go('Training');await wait('Passage scorer');await snap(380,'train','Training on 60 examples');
 const grid=page.locator('[data-testid=stDataFrame]').first();await grid.scrollIntoViewIfNeeded();await page.locator('[data-testid=stMain]').evaluate(el=>el.scrollTop+=500);await grid.hover();await page.mouse.wheel(0,316);await page.waitForTimeout(800);await snap(403,'rows','Hard negative and final order');
 await top();await go('Search');await wait('Ten public cases');await snap(421,'scores','Compare the two runs');
 await go('Research');await select(1,'Q02');await search();await click('Hybrid + reranker');await scroll('Result order');await snap(440,'rank','Hybrid plus reranker');
 await go('Client review');await click('Meeting minutes');await wait('Draft minutes');await click('Inspect all predicted roles');await scroll('Inspect all predicted roles');await page.locator('[data-testid=stMain]').evaluate(el=>el.scrollTop+=290);await snap(463,'roles','Predicted roles');
 await click('Inspect all predicted roles');await scroll('Actions');await page.locator('[data-testid=stMain]').evaluate(el=>el.scrollTop+=290);await snap(484,'minutes','Action items and gaps');
 await click('Proposals and open questions');await scroll('Proposals and open questions');await snap(507,'proposal','Proposal and later decision');
 await go('Evaluation');await go('Meeting roles');await wait('Fine-tuned macro-F1');await snap(530,'metrics','Before and after fine-tuning');
 await go('Client review');await click('Ask about an invoice');await snap(548,'a','Client A invoice');
 await select(0,'B · Malabar Trading');await wait('INR 160,000');await top();await snap(575,'b','Client B invoice');
 await go('Research');await select(1,'Q01');await snap(584,'query','Simulate an encoder outage');await click('Simulate outage');await search();await wait('Meaning search unavailable');await snap(602,'failure','Encoder unavailable');await scroll('Ranked passages');await snap(615,'fallback','Keyword fallback');
 await go('Evaluation');await go('Performance');await wait('Identical top 20 orders');await snap(655,'perf','Retrieval performance');
 await select(0,'A · Aster Components');await wait('Save reply payment citation');await top();await snap(675,'end','Limitations and next steps');
  await cdp.send('Page.stopScreencast');
  console.log('seconds',timeline.reduce((a,x)=>a+x.sec,0));
 }catch(e){
   console.log((await page.locator('body').innerText()).slice(0,1750));
   await page.screenshot({path:out+'/error.png'});throw e
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

