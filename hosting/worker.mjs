// Public files are injected by build.mjs. Identity comes from the hosting gateway.
const files=/*ASSETS*/{}
function json(body,status=200){return Response.json(body,{status,headers:{'Cache-Control':'private, no-store'}})}
const cards=/*CARDS*/[]
async function community(req,db,url,id,admin){
 const today=new Date().toISOString().slice(0,10)
 const write=req.method==='PUT'
 if(req.method!=='GET'&&!write)return json({error:'Unsupported method'},405)
 if(write&&(req.headers.get('Origin')!==url.origin||req.headers.get('X-Roundbook')!=='1'))return json({error:'Invalid origin'},403)
 if(url.pathname==='/api/health'){
  if(write)return json({error:'Read only'},405)
  await snapshot(db)
  const info=(await db.prepare(`SELECT day AS snapshot,
    CASE WHEN json_valid(payload) THEN
      json_type(payload,'$.favorites')='array' AND json_type(payload,'$.picks')='array'
      AND json_type(payload,'$.hidden')='array' AND json_type(payload,'$.edits')='array'
    ELSE 0 END AS valid FROM daily_snapshot ORDER BY day DESC LIMIT 1`).all()).results[0]
  const ready=info?.snapshot===today&&info.valid===1
  return json({status:ready?'ready':'degraded',snapshot:info?.snapshot||null},ready?200:503)
 }
 if(url.pathname==='/api/metrics'){
  if(!admin||write)return json({error:'Administrator required'},403)
  const metrics=(await db.prepare('SELECT * FROM daily_metric ORDER BY day DESC LIMIT 60').all()).results
  const backups=(await db.prepare('SELECT day, length(payload) AS size FROM daily_snapshot ORDER BY day DESC LIMIT 7').all()).results
  return json({metrics,backups,today})
 }
 if(url.pathname.startsWith('/api/metric/')){
  const kind=url.pathname.slice(12)
  if(!write||!['view','error'].includes(kind))return json({error:'Invalid metric'},400)
  await db.prepare('INSERT INTO daily_metric VALUES(?,?,1) ON CONFLICT(day,kind) DO UPDATE SET total=total+1').bind(today,kind).run()
  return json({ok:true})
 }
 if(write){
  if(!id)return json({error:'Sign in first'},401)
  const [, , ,day,fighter]=url.pathname.split('/')
  if(!cards.some(c=>c.day===day&&c.ids.includes(fighter)&&day>today))return json({error:'Invalid or closed matchup'},400)
  await db.prepare('INSERT OR REPLACE INTO fan_pick VALUES(?,?,?)').bind(id,day,fighter).run()
 }
 const confirmed=new Map(cards.filter(c=>c.winner).map(c=>[c.day,c.winner]))
 for(const row of (await db.prepare("SELECT entry,value FROM published_edit WHERE entry LIKE 'round:%'").all()).results){
  const day=row.entry.slice(6)
  const winner=row.value.split(' · ')[0].slice(7)
  if(!confirmed.has(day)&&row.value.startsWith('Winner ')&&cards.some(c=>c.day===day&&c.ids.includes(winner)))confirmed.set(day,winner)
 }
 const mine={},votes={},scores=new Map(),distribution=new Map()
 for(const row of (await db.prepare('SELECT * FROM fan_pick').all()).results){
  const card=cards.find(c=>c.day===row.day&&c.ids.includes(row.fighter))
  if(!card)continue
  if(row.owner===id)mine[row.day]=row.fighter
  const k=row.day+row.fighter
  votes[k]=(votes[k]||0)+1
  scores.set(row.owner,(scores.get(row.owner)||0)+Number(confirmed.get(card.day)===row.fighter))
 }
 for(const n of scores.values())distribution.set(n,(distribution.get(n)||0)+1)
 return json({mine,votes,players:scores.size,points:scores.get(id)||0,scored:confirmed.size,closed:cards.filter(c=>c.day<=today).map(c=>c.day),table:[...distribution].sort((a,b)=>b[0]-a[0]).map(([score,players])=>({score,players}))})
}
async function snapshot(db){
 const day=new Date().toISOString().slice(0,10)
 if((await db.prepare('SELECT day FROM daily_snapshot WHERE day=?').bind(day).all()).results.length)return
 await db.prepare(`INSERT OR IGNORE INTO daily_snapshot SELECT ?, json_object(
 'favorites',json((SELECT json_group_array(json_array(owner,fighter)) FROM cloud_favorite)),
 'picks',json((SELECT json_group_array(json_array(owner,day,fighter)) FROM fan_pick)),
 'hidden',json((SELECT json_group_array(fighter) FROM hidden_portrait)),
 'edits',json((SELECT json_group_array(json_array(entry,value,source)) FROM published_edit)))`).bind(day).run()
 await db.prepare("DELETE FROM daily_snapshot WHERE day < date('now','-6 days')").run()
 await db.prepare("DELETE FROM daily_metric WHERE day < date('now','-29 days')").run()
}

async function account(req,env,url){
 const id=req.headers.get('oai-authenticated-user-id')
 const email=req.headers.get('oai-authenticated-user-email')?.trim().toLowerCase()
 const admin=Boolean(id&&(env.ADMIN_USER_ID?id===env.ADMIN_USER_ID:email&&email===env.ADMIN_SIGNIN_EMAIL?.trim().toLowerCase()))
 const match=url.pathname.match(/^\/api\/(favorites|admin\/hidden)\/([a-z0-9-]{1,160})$/)
 const db=env.DB
 if(/^\/api\/(league|health|metrics?)(\/|$)/.test(url.pathname))return community(req,db,url,id,admin)
 const edit=url.pathname.match(/^\/api\/admin\/(photo|title|round)\/([a-z0-9-]{1,160})$/)
 if(edit || (url.pathname==='/api/editorial'&&req.method==='GET')){
   if(edit){
    if(!id||!admin||req.headers.get('Origin')!==url.origin||req.headers.get('X-Roundbook')!=='1')return json({error:'Administrator required'},403)
    const key=edit[1]+':'+edit[2]
    if(req.method==='DELETE')await db.prepare('DELETE FROM published_edit WHERE entry=?').bind(key).run()
    else if(req.method==='PUT'){
      let {value,source}=await req.json().catch(()=>({}))
      if(typeof source!=='string'||typeof value!=='string'||source.length>1024||value.length>1024||!/^https:\/\/[a-z0-9.-]+\/\S+$/i.test(source))return json({error:'Provide a public HTTPS reference'},400)
      if(edit[1]==='round'){
        const card=cards.find(c=>c.day===edit[2])
        if(!card||source!==card.url||!/^Round [1-5] (started|complete)$/.test(value)&&!card.ids.some(id=>value==='Winner '+id)&&value!=='Draw'&&value!=='No contest')return json({error:'Select a scheduled bout and a valid status'},400)
        if(Date.now()<Date.parse(card.day+'T00:00:00Z'))return json({error:'This card has not started yet'},400)
        value += ' · '+new Date().toISOString()
      }else if(edit[1]==='photo'){
        if(!/^https:\/\/(upload|thumb)\.wikimedia\.org\/wikipedia\/commons\//.test(value)||!source.startsWith('https://commons.wikimedia.org/wiki/'))return json({error:'Use a Wikimedia Commons image and its file page'},400)
      }else if(!['Defense','New champion','Vacant','Retained','No decision'].includes(value))return json({error:'Invalid classification'},400)
      await db.prepare('INSERT OR REPLACE INTO published_edit (entry,value,source) VALUES (?,?,?)').bind(key,value,source).run()
    }else return json({error:'Unsupported method'},405)
   }
   const rows=(await db.prepare('SELECT entry,value,source FROM published_edit').all()).results
   return json({edits:Object.fromEntries(rows.map(({entry,value,source})=>[entry,{value,source}]))})
 }
 if(match){
 if(!id)return json({error:'Sign in first'},401)
 if(req.headers.get('Origin')!==url.origin||req.headers.get('X-Roundbook')!=='1')return json({error:'Invalid origin'},403)
 const add=req.method==='PUT'
 if(!add&&req.method!=='DELETE')return json({error:'Unsupported method'},405)
 if(match[1]==='admin/hidden'){
 if(!admin)return json({error:'Administrator required'},403)
 await db.prepare(add?'INSERT OR IGNORE INTO hidden_portrait (fighter) VALUES (?)':'DELETE FROM hidden_portrait WHERE fighter=?').bind(match[2]).run()
 }else{
 await db.prepare(add?'INSERT OR IGNORE INTO cloud_favorite (owner,fighter) VALUES (?,?)':'DELETE FROM cloud_favorite WHERE owner=? AND fighter=?').bind(id,match[2]).run()
 }
 }else if(url.pathname!=='/api/session'||req.method!=='GET')return json({error:'Not found'},404)
 const hidden=(await db.prepare('SELECT fighter FROM hidden_portrait').all()).results.map(x=>x.fighter)
 if(!id)return json({user:null,hidden})
 const favorites=(await db.prepare('SELECT fighter FROM cloud_favorite WHERE owner=?').bind(id).all()).results.map(x=>x.fighter)
 return json({user:{username:'My fighters',cloud:true,admin,favorites},hidden})
}
export default {async fetch(req,env,ctx){
 const url=new URL(req.url),path=url.pathname
 if(ctx&&req.method==='GET'&&path==='/api/session')ctx.waitUntil(snapshot(env.DB))
 if(path.startsWith('/api/')){
 try{return await account(req,env,url)}catch{return json({error:'Account storage unavailable'},503)}
 }
 if(req.method!=='GET'&&req.method!=='HEAD')return new Response(null,{status:405})
 const key=path==='/'?'/index.html':path
 if(!Object.hasOwn(files,key))return new Response('Not found',{status:404})
 const [type,encoded]=files[key]
 const bytes=Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) : Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 return new Response(req.method==='HEAD'?null:bytes,{headers:{'Content-Type':type,'Cache-Control':key.startsWith('/assets/')?'public, max-age=31536000, immutable':'no-cache','X-Content-Type-Options':'nosniff'}})
}}
