// usage: CHROME=<path> WS_MODULE=<ws> node capture.js <outDir> <baseUrl>
const {spawn} = require('child_process'); const http = require('http');
const fs = require('fs'); const path = require('path');
const WebSocket = require(process.env.WS_MODULE || 'ws');
const [outDir, base] = process.argv.slice(2); fs.mkdirSync(outDir, {recursive: true});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const getJSON = url => new Promise((res, rej) => http.get(url, r => {let d=''; r.on('data',c=>d+=c); r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}});}).on('error', rej));
(async () => {
  const chrome = spawn(process.env.CHROME, ['--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--remote-debugging-port=9344','--user-data-dir=/tmp/resumematch/chrome-prof','about:blank'], {stdio:'ignore'});
  let targets;
  for (let i=0;i<60;i++){ try{ targets=await getJSON('http://127.0.0.1:9344/json/list'); if(targets.length) break; }catch(e){} await sleep(250); }
  const page = targets.find(t=>t.type==='page');
  const ws = new WebSocket(page.webSocketDebuggerUrl,{perMessageDeflate:false,maxPayload:256*1024*1024});
  await new Promise(r=>ws.on('open',r));
  let id=0; const pending={}, waiters=[];
  ws.on('message',m=>{const msg=JSON.parse(m); if(msg.id&&pending[msg.id]){pending[msg.id](msg);delete pending[msg.id];} else if(msg.method){waiters.filter(w=>w.ev===msg.method).forEach(w=>{w.res(msg);waiters.splice(waiters.indexOf(w),1);});}});
  const send=(method,params={})=>new Promise((res,rej)=>{const i=++id;pending[i]=m=>m.error?rej(new Error(method+': '+JSON.stringify(m.error))):res(m.result);ws.send(JSON.stringify({id:i,method,params}));});
  const once=ev=>new Promise(res=>waiters.push({ev,res}));
  const evalJS=async expr=>(await send('Runtime.evaluate',{expression:expr,awaitPromise:true,returnByValue:true})).result.value;
  const shot=async label=>{const r=await send('Page.captureScreenshot',{format:'png'});const f=path.join(outDir,label+'.png');fs.writeFileSync(f,Buffer.from(r.data,'base64'));console.log('shot',f);};
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:1,mobile:false});
  const l=once('Page.loadEventFired'); await send('Page.navigate',{url:base+'/'}); await l; await sleep(700);
  await shot('screenshot-home');
  await evalJS(`document.querySelector('#sample').click()`);
  await sleep(2200);
  await evalJS(`document.querySelector('#results').scrollIntoView()`); await sleep(600);
  await shot('screenshot-results');
  await evalJS(`document.querySelector('#checks').scrollIntoView()`); await sleep(600);
  await shot('screenshot-checks');
  ws.close(); chrome.kill('SIGKILL'); process.exit(0);
})().catch(e=>{console.error(e);process.exit(1);});
