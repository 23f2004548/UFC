// Public files are injected by build.mjs. Identity comes from the hosting gateway.
const files=/*ASSETS*/{}
function json(body,status=200){return Response.json(body,{status,headers:{'Cache-Control':'private, no-store'}})}
async function account(req,env,url){
 const id=req.headers.get('oai-authenticated-user-id')
 const admin=Boolean(id&&env.ADMIN_USER_ID&&id===env.ADMIN_USER_ID)
 const match=url.pathname.match(/^\/api\/(favorites|admin\/hidden)\/([a-z0-9-]{1,160})$/)
 const db=env.DB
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
export default {async fetch(req,env){
 const url=new URL(req.url),path=url.pathname
 if(path.startsWith('/api/')){
 try{return await account(req,env,url)}catch{return json({error:'Account storage unavailable'},503)}
 }
 if(req.method!=='GET'&&req.method!=='HEAD')return new Response(null,{status:405})
 const key=path==='/'?'/index.html':path
 if(!Object.hasOwn(files,key))return new Response('Not found',{status:404})
 const [type,encoded]=files[key]
 const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 return new Response(req.method==='HEAD'?null:bytes,{headers:{'Content-Type':type,'Cache-Control':key.startsWith('/assets/')?'public, max-age=31536000, immutable':'no-cache','X-Content-Type-Options':'nosniff'}})
}}
