// Public files are injected by build.mjs. Identity comes from the hosting gateway.
const files=/*ASSETS*/{}
function json(body,status=200){return Response.json(body,{status,headers:{'Cache-Control':'private, no-store'}})}
async function account(req,env,url){
 const id=req.headers.get('oai-authenticated-user-id')
 const email=req.headers.get('oai-authenticated-user-email')?.trim().toLowerCase()
 const admin=Boolean(id&&(env.ADMIN_USER_ID?id===env.ADMIN_USER_ID:email&&email===env.ADMIN_SIGNIN_EMAIL?.trim().toLowerCase()))
 const match=url.pathname.match(/^\/api\/(favorites|admin\/hidden)\/([a-z0-9-]{1,160})$/)
 const db=env.DB
 const edit=url.pathname.match(/^\/api\/admin\/(photo|title)\/([a-z0-9-]{1,160})$/)
 if(edit || (url.pathname==='/api/editorial'&&req.method==='GET')){
   if(edit){
    if(!id||!admin||req.headers.get('Origin')!==url.origin||req.headers.get('X-Roundbook')!=='1')return json({error:'Administrator required'},403)
    const key=edit[1]+':'+edit[2]
    if(req.method==='DELETE')await db.prepare('DELETE FROM published_edit WHERE entry=?').bind(key).run()
    else if(req.method==='PUT'){
      const {value,source}=await req.json().catch(()=>({}))
      if(typeof source!=='string'||typeof value!=='string'||source.length>1024||value.length>1024||!/^https:\/\/[a-z0-9.-]+\/\S+$/i.test(source))return json({error:'Provide a public HTTPS reference'},400)
      if(edit[1]==='photo'){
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
export default {async fetch(req,env){
 const url=new URL(req.url),path=url.pathname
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
