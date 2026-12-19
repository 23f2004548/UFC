import {test} from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import worker from './worker.mjs'
const db=new DatabaseSync(':memory:')
db.exec(readFileSync(new URL('./drizzle/0000_roundbook.sql',import.meta.url),'utf8'))
const env={ADMIN_USER_ID:'owner',DB:{prepare(q){const stmt=db.prepare(q);return {all:()=>({results:stmt.all()}),bind:(...args)=>({all:()=>({results:stmt.all(...args)}),run:()=>stmt.run(...args)})}}}}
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
