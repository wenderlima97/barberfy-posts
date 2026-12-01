// Mock do Supabase para capturar telas reais do app com dados de demonstração
const UID='00000000-0000-4000-8000-000000000001', SHOP='00000000-0000-4000-8000-0000000000aa';
const b64=o=>Buffer.from(JSON.stringify(o)).toString('base64url');
const exp=Math.floor(Date.now()/1000)+86400*30;
const jwt=b64({alg:'HS256',typ:'JWT'})+'.'+b64({sub:UID,role:'authenticated',exp,email:'demo@barberfy.app',aud:'authenticated'})+'.sig';
const user={id:UID,aud:'authenticated',role:'authenticated',email:'demo@barberfy.app',user_metadata:{full_name:'Carlos Mendes'},app_metadata:{provider:'email'},created_at:'2026-10-01T00:00:00Z'};
const session={access_token:jwt,refresh_token:'r',token_type:'bearer',expires_in:86400*30,expires_at:exp,user};
const barbers=[
 {id:'b1',user_id:'u1',barbershop_id:SHOP,display_name:'Rafael',avatar_url:null,commission_percentage:50,active:true,bio:'Degradê e navalhado',specialty:'Degradê',working_hours:null,created_at:'2026-10-02',profiles:{full_name:'Rafael Souza',phone:'(11) 90000-0001'}},
 {id:'b2',user_id:'u2',barbershop_id:SHOP,display_name:'Diego',avatar_url:null,commission_percentage:45,active:true,bio:'Barba e acabamento',specialty:'Barba',working_hours:null,created_at:'2026-10-03',profiles:{full_name:'Diego Lima',phone:'(11) 90000-0002'}},
 {id:'b3',user_id:'u3',barbershop_id:SHOP,display_name:'Lucas',avatar_url:null,commission_percentage:40,active:true,bio:'Corte social',specialty:'Social',working_hours:null,created_at:'2026-10-04',profiles:{full_name:'Lucas Alves',phone:'(11) 90000-0003'}},
];
function appts(){const out=[];const now=new Date();let s=1;const r=()=>{s=(s*9301+49297)%233280;return s/233280};
 const cnt={b1:62,b2:48,b3:35};const prices=[40,45,50,35,70,60];
 for(const b of barbers){for(let i=0;i<cnt[b.id];i++){const d=new Date(now);d.setDate(d.getDate()-Math.floor(r()*29));
  const st=r()<0.86?'completed':(r()<0.5?'cancelled':'scheduled');out.push({id:'a'+out.length,barber_id:b.id,barbershop_id:SHOP,status:st,total_price:prices[Math.floor(r()*prices.length)],scheduled_at:d.toISOString()})}}
 return out}
const shop={id:SHOP,name:'Barbearia Exemplo',owner_id:UID,selected_plan_type:'premium',subscription_expires_at:'2027-12-31T00:00:00Z',trial_ends_at:null,active:true,logo_url:null,slug:'barbearia-exemplo',sequential_id:1,subscription_plan:{type:'premium',name:'Premium',price:29.9},subscription_plans:{max_barbers:99,type:'premium',name:'Premium',price:29.9}};
const tables={profiles:[{id:'p0',user_id:UID,full_name:'Carlos Mendes',phone:'(11) 90000-0000',avatar_url:null,birth_date:null}],user_roles:[{role:'barbershop_owner',user_id:UID}],barbershops:[shop],owner_preferences:[{user_id:UID,active_barbershop_id:SHOP}],barbers,appointments:appts()};
const extra={};
async function install(page,{log=false,fixtures={}}={}){
 Object.assign(extra,fixtures);
 await page.addInitScript(([k,v])=>{localStorage.setItem(k,v)},['sb-mamfnhyfnuyyhqbbbnbh-auth-token',JSON.stringify(session)]);
 await page.route('**/*.supabase.co/**',async route=>{const req=route.request();const u=new URL(req.url());
  if(u.pathname.startsWith('/auth/v1/user'))return route.fulfill({json:user});
  if(u.pathname.startsWith('/auth/v1/'))return route.fulfill({json:session});
  if(u.pathname.startsWith('/rest/v1/rpc/')){const fn=u.pathname.split('/').pop();if(log)console.log('RPC',fn);return route.fulfill({json:extra['rpc:'+fn]??null})}
  if(u.pathname.startsWith('/rest/v1/')){const t=u.pathname.split('/').pop();
   if(req.method()!=='GET'&&req.method()!=='HEAD')return route.fulfill({status:201,json:[]});
   let rows=extra[t]??tables[t];if(log)console.log('GET',t,u.search.slice(0,160),rows?'':'(vazio)');rows=rows||[];
   const single=(req.headers()['accept']||'').includes('vnd.pgrst.object');
   if(single)return route.fulfill({json:rows[0]??null,status:rows[0]?200:406});
   return route.fulfill({json:rows,headers:{'content-range':`0-${rows.length}/${rows.length}`}})}
  if(u.pathname.startsWith('/functions/v1/')){if(log)console.log('FN',u.pathname);return route.fulfill({json:extra['fn:'+u.pathname.split('/').pop()]??{}})}
  if(u.pathname.startsWith('/realtime'))return route.abort();
  return route.fulfill({json:{}})});
}
module.exports={install,tables,SHOP,UID};
