const {chromium}=require('playwright');const {install}=require('./mock');
const HIDE=`(()=>{for(const el of document.querySelectorAll('body *')){const s=getComputedStyle(el);if(s.position==='fixed'){const r=el.getBoundingClientRect();if(r.right>innerWidth-120&&r.bottom>innerHeight-120&&r.width<140)el.style.display='none'}}})()`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:3});
await install(p,{});await p.goto('http://127.0.0.1:8080/barbers');await p.waitForTimeout(3000);
await p.getByText('Desempenho').first().click();await p.waitForTimeout(2500);await p.evaluate(HIDE);
async function el(text,levels,out,pad=8,idx=0){const box=await p.evaluate(([t,l,IDX])=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n,k=0;while(n=w.nextNode()){if(n.textContent.trim().toLowerCase().startsWith(t.toLowerCase())&&k++==IDX){let e=n.parentElement;for(let i=0;i<l;i++)e=e.parentElement;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}}return null},[text,levels,idx]);
 await p.waitForTimeout(400);const r=await p.evaluate(([t,l,IDX])=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n,k=0;while(n=w.nextNode()){if(n.textContent.trim().toLowerCase().startsWith(t.toLowerCase())&&k++==IDX){let e=n.parentElement;for(let i=0;i<l;i++)e=e.parentElement;const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}}},[text,levels,idx]);
 await p.screenshot({path:out,clip:{x:r.x-pad,y:r.y-pad,width:r.width+2*pad,height:r.height+2*pad}});console.log(out,Math.round(r.width),Math.round(r.height))}
await el('A PAGAR ESTA SEMANA',4,'shots/c-semana.png');
await el('A PAGAR ESTE MÊS',4,'shots/c-mes.png');
await el('serviços no total',4,'shots/c-rafael.png',8,0);
await el('serviços no total',4,'shots/c-diego.png',8,1);
await el('serviços no total',4,'shots/c-lucas.png',8,2);
await el('Desempenho por Barbeiro',4,'shots/c-grafico.png');
await b.close()})();
