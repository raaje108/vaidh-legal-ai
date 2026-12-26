const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out='output/playwright', timeline=[];
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:960}});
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
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:90,maxWidth:1440,maxHeight:960,everyNthFrame:1});
  await shot('open',8,"Vaidh  /  Two parties report different payments. Every filled cell opens its source.");
  await click('INR 80,000'); await wait("Source evidence");
  await shot('amount',9,"The petition reports a partial receipt. Its invoice date cannot fill the missing receipt date.");
  await page.keyboard.press('Escape'); await page.waitForTimeout(400);
  await click('Sources');await wait('Inspect a source');
  await select(1,'controlled_ocr_hi_scan.pdf');
  await shot('ocr',10,"The Hindi scan has no text layer. Local OCR retains the amounts and the negation.");
  await click('Import a PDF or check an identical upload');
  await page.locator('input[type=file]').setInputFiles('Applied_AI_Student_Pack/Applied_AI_Student_Pack/data/raw_pdfs/statute_contract_source_hi_duplicate.pdf');
  await page.getByRole('button',{name:'Import page'}).click(); await wait('Identical SHA');
  await shot('duplicate',8,"I compare the original bytes with SHA-256. The duplicate filename becomes an alias.");
  await click('Research'); await wait('Research the library'); await select(1,'Client A petition');
  await top();
  await shot('petition',9,"The petition supplies the issue. Only public law enters the shared search index.");
  await page.getByRole('button',{name:'Search',exact:true}).click(); await wait('Answer from the record');
  await scroll('Answer from the record');
  await shot('answer',11,"Hybrid combines word and embedding ranks. Extractive answers keep the source language.");
  await click('Hybrid + reranker');await wait('Ranked passages');await scroll('Ranked passages');
  await shot('rerank',10,"The trained scorer reorders one 20-passage pool. The selected run won a validation tie.");
  await top();await select(1,'Q09');await click('Follow source links');
  await page.getByRole('button',{name:'Search',exact:true}).click();await wait('Examined paths');await scroll("Retrieved passage");
  await shot('graph',10,"One graph links ten records. For Q09 only statutes can supply passages, even after traversal.");
  await click('Retrieved passage');await wait('Public source');
  await shot('statute',9,"The link opens the Contract Act on physical page 31. Mentioning a law does not imply endorsement.");
  await page.keyboard.press('Escape');await page.waitForTimeout(400);
  await click('Client review'); await wait('Save reply payment citation');await top();
  await click("Save reply payment citation");await click("Corrected · v2");await wait("30 March 2026");
  await shot('revision',8,"Selecting the correction changes the stated payment date. The petition date stays missing.");
  await click('Open saved citation · response_v1.pdf');await wait("Superseded");
  await shot('old',9,"Old links resolve the immutable version, page and offsets. The earlier wording stays available.");
  await page.keyboard.press('Escape');await page.waitForTimeout(400);await scroll("Open matter-a-response · v1");
  await shot('claims',10,"C03 and C04 keep the claim fixed. Changing just the cited reply reverses the verdict.");
  await click('Meeting minutes');await wait('Draft minutes');await scroll('Actions');
  await click('Inspect all predicted roles');await page.waitForTimeout(500);
  await shot('roles',9,"I fine-tuned a two-layer BERT on 80 meetings. A historical date was misread as a deadline.");
  await click('Inspect all predicted roles');await scroll('Actions');
  await page.locator('[data-testid="stMain"]').evaluate(el=>el.scrollTop+=300);
  await shot('minutes',10,"The minutes combine predictions with assignment and deadline rules. Unknown fields stay open.");
  await click("Evaluation");await wait("Ten public cases");await top();
  await shot('scores',11,"The cosine run scored higher publicly. The preferred model remains the validation choice.");
  await scroll('Graph off and on');
  await shot('negative',10,"The graph hurt Q01 by promoting other mentions above the checked passage. It stays optional.");
  await top();await click('Meeting roles');await wait('Fine-tuned macro-F1');
  await shot('metrics',10,"Macro-F1 gives every role equal weight. Document status and factual assertions remain difficult.");
  await click('Performance');await wait('Identical top 20 orders');
  await shot('perf',10,"Precomputing vector norms reduced median search time. The top 20 stayed identical across runs.");
  await click('Research');await wait("Research the library");await top();
  await select(1,"Q01");await click("Simulate outage");await page.getByRole('button',{name:'Search',exact:true}).click();
  await wait("Meaning search unavailable");
  await shot('problem',8,"A simulated encoder outage exposes a trace ID and a limited word search. No answer is invented.");
  await select(0,'B · Malabar Trading');await wait('INR 160,000');await top();
  const body=await page.locator('body').innerText();
  if(/A-CEDAR-741|28 March 2026|30 March 2026|Meeting minutes|Client A petition/.test(body)) throw Error("Scope failure");
  await shot('isolation',10,"The same invoice number now yields Malabar’s own evidence. A’s meeting and saved results disappear.");
  await cdp.send('Page.stopScreencast');
  console.log('seconds',timeline.reduce((a,x)=>a+x.sec,0));
 }catch(e){
   console.log((await page.locator('body').innerText()).slice(0,1750));
   await page.screenshot({path:out+'/error.png'});throw e
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
