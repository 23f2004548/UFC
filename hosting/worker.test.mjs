import {test} from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import worker from './worker.mjs'
const db=new DatabaseSync(':memory:')
db.exec(readFileSync(new URL('./drizzle/0000_roundbook.sql',import.meta.url),'utf8'))
const env={ADMIN_USER_ID:'owner',DB:{prepare(q){const stmt=db.prepare(q);return {run:()=>stmt.run(),all:()=>({results:stmt.all()}),bind:(...args)=>({all:()=>({results:stmt.all(...args)}),run:()=>stmt.run(...args)})}}}}
const origin='https://test.example'
const call=(user,path='session',method='GET',from=origin)=>worker.fetch(new Request(origin+'/api/'+path,{method,headers:{origin:from,'X-Roundbook':'1','oai-authenticated-user-id':user}}),env)
test('favorites persist per user and never leak to visitors',async()=>{
 const path='favorites/jon-jones'
 assert.equal((await call('',path,'PUT')).status,401)
 assert.equal((await call('a',path,'PUT','https://other.example')).status,403)
 await call('a',path,'PUT')
 assert.deepEqual((await (await call('a')).json()).user.favorites,['jon-jones'])
 assert.deepEqual((await (await call('b')).json()).user.favorites,[])
 await call('a',path,'DELETE')
 assert.deepEqual((await (await call('a')).json()).user.favorites,[])
})
test('only designated admin can hide or restore a photo',async()=>{
 const path='admin/hidden/jon-jones'
 assert.equal((await call('reader',path,'PUT')).status,403)
 assert.deepEqual((await (await call('owner',path,'PUT')).json()).hidden,['jon-jones'])
 assert.deepEqual((await (await call('owner',path,'DELETE')).json()).hidden,[])
})
db.exec(readFileSync(new URL('./drizzle/0001_edits.sql',import.meta.url),'utf8'))
test('hosted role requires the signed-in identity and exact configured email', async()=>{
 const config={DB:env.DB,ADMIN_SIGNIN_EMAIL:'owner@example.org'}
 const check=(id,email)=>worker.fetch(new Request(origin+'/api/admin/title/abc',{method:'PUT',headers:{origin,'X-Roundbook':'1','oai-authenticated-user-id':id,'oai-authenticated-user-email':email},body:JSON.stringify({source:'https://www.ufc.com/events',value:'Defense'})}),config)
 assert.equal((await check('','owner@example.org')).status,403)
 assert.equal((await check('other','other@example.org')).status,403)
 assert.equal((await check('owner','OWNER@example.org')).status,200)
 assert.equal((await (await call('','editorial')).json()).edits['title:abc'].value,'Defense')
})
db.exec(readFileSync(new URL('./drizzle/0002_community.sql',import.meta.url),'utf8'))
test('analytics are aggregate and restricted to owner',async()=>{
 assert.equal((await call('','metric/view','PUT')).status,200)
 assert.equal((await call('b','metrics')).status,403)
 assert.equal((await (await call('owner','metrics')).json()).metrics[0].total,1)
})
test('daily snapshots are idempotent and preserve picks',async()=>{
 db.exec("INSERT INTO fan_pick VALUES('visitor','2001-01-01','red')")
 for(let i=0;i<2;i++){
 const tasks=[]
 await worker.fetch(new Request(origin+'/api/health'),env,{waitUntil:p=>tasks.push(p)})
 await Promise.all(tasks)
 }
 const copies=db.prepare('SELECT payload FROM daily_snapshot').all()
 assert.equal(copies.length,1)
 assert.equal(JSON.parse(copies[0].payload).picks[0][2],'red')
})
test('one pick per user, no closed votes or disclosure of other picks',async()=>{
 const source=readFileSync(new URL('./worker.mjs',import.meta.url),'utf8').replace('/*CARDS*/[]',JSON.stringify([{day:'2099-01-01',ids:['a','b']},{day:'2001-01-01',ids:['red','blue'],winner:'red'}]))
 const app=(await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))).default
 const vote=(id,path,method='PUT')=>app.fetch(new Request(origin+'/api/league'+path,{method,headers:{origin,'X-Roundbook':'1','oai-authenticated-user-id':id}}),env)
 assert.equal((await vote('','/2099-01-01/a')).status,401)
 assert.equal((await vote('a','/2001-01-01/red')).status,400)
 await vote('a','/2099-01-01/a')
 await vote('a','/2099-01-01/b')
 const result=await (await vote('visitor','','GET')).json()
 assert.equal(result.points,1)
 assert.equal(result.mine['2099-01-01'],undefined)
 assert.equal(result.votes['2099-01-01b'],1)
 assert.equal(result.votes['2099-01-01a'],undefined)
})
test('round reports require owner, matching source and valid time',async()=>{
 const fixture={day:'2001-01-01',ids:['red','blue'],url:'https://www.ufc.com/event/test'}
 const source=readFileSync(new URL('./worker.mjs',import.meta.url),'utf8').replace('/*CARDS*/[]',JSON.stringify([fixture]))
 const app=(await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))).default
 const post=(id,value,source=fixture.url)=>app.fetch(new Request(origin+'/api/admin/round/'+fixture.day,{method:'PUT',headers:{origin,'X-Roundbook':'1','oai-authenticated-user-id':id},body:JSON.stringify({value,source})}),env)
 assert.equal((await post('guest','Round 1 started')).status,403)
 assert.equal((await post('owner','Round 6 started')).status,400)
 assert.equal((await post('owner','Winner red','https://example.org/other')).status,400)
 assert.equal((await post('owner','Winner red')).status,200)
 const r=await app.fetch(new Request(origin+'/api/league',{headers:{'oai-authenticated-user-id':'visitor'}}),env)
 assert.equal((await r.json()).points,1)
})
test('health waits for a current backup and rejects corrupted snapshots',async()=>{
 const response=await call('','health')
 assert.equal(response.status,200)
 assert.equal((await response.json()).snapshot,new Date().toISOString().slice(0,10))
 const summary=await (await call('owner','metrics')).json()
 assert.equal(summary.backups.length,1)
 assert.equal('payload' in summary.backups[0],false)
 db.exec('SAVEPOINT damaged')
 try{
 db.exec("UPDATE daily_snapshot SET payload='not JSON'")
 assert.equal((await call('','health')).status,503)
 db.exec("UPDATE daily_snapshot SET payload='{}'")
 assert.equal((await call('','health')).status,503)
 }finally{db.exec('ROLLBACK TO damaged; RELEASE damaged')}
})
