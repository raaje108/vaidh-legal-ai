const { chromium } = require('playwright');
const fs=require('fs'); fs.mkdirSync('output/playwright',{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage({viewport:{width:1440,height:900}})
 page.on("pageerror",err=>console.log(err.message))
 await page.goto('http://127.0.0.1:8518')
 await page.waitForTimeout(3300)
 console.log((await page.locator("body").innerText()).slice(0,1700))
 await page.screenshot({path:'output/playwright/initial.png'})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
