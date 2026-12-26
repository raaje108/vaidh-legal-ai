const {chromium}=require("playwright");
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
 const p=await b.newPage();p.setDefaultTimeout(45000);
 await p.goto("http://127.0.0.1:8518");
 const click=async(label)=>p.getByText(label,{exact:true}).first().click();
 await click("Corrected · v2");await p.getByText("30 March 2026",{exact:true}).first().waitFor();
 await click("Research");
 await p.getByPlaceholder("What limit does Section 74 place on compensation?").fill("What happens to compensation where the contract includes a penalty?");
 await p.getByRole('button',{name:"Search",exact:true}).click();
 await p.getByText("Answer from the record",{exact:true}).waitFor();
 await p.getByText("Ranked passages",{exact:true}).waitFor();
 console.log("Typed question passed");
 await click("Client review");await p.getByText('30 March 2026',{exact:true}).first().waitFor();
 console.log("Revision retained");
 await click("Meeting minutes");await p.getByText(/Draft minutes for human review/).waitFor();
 await p.getByRole("combobox").first().click(); await p.getByRole("option",{name:"B · Malabar Trading",exact:true}).click();
 await p.getByText("INR 160,000",{exact:true}).first().waitFor();await p.waitForTimeout(500);
 if(/A-CEDAR|Arjun|Nisha|Meera|28 March 2026|30 March 2026|Meeting minutes|Draft minutes|30 March/i.test(await p.locator("body").innerText())) throw Error("Client leakage");
 console.log("Scope check passed after warming private minutes");
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
