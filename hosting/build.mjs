import {readFileSync,writeFileSync,readdirSync,mkdirSync} from "node:fs"
import {extname,resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import {fixtures} from '../frontend/app/editorial.js'
import {gunzipSync} from 'node:zlib'
const base=dirname(fileURLToPath(import.meta.url))
const input=resolve(base,process.env.INPUT_DIR||'../frontend/dist')
const output=resolve(process.argv[2]||'worker')
const types={'.json':'application/json','.woff':'font/woff','.js':'application/javascript','.css':'text/css','.woff2':'font/woff2','.webp':'image/webp','.svg':'image/svg+xml','.png':'image/png','.webmanifest':'application/manifest+json','.html':'text/html; charset=utf-8','.bin':'application/octet-stream'}
const files={}
const site=new URL(process.env.PUBLIC_ORIGIN||'https://roundbook-ufc.ornatesesame512.chatgpt.site').origin
files['/robots.txt']=['text/plain',Buffer.from('User-agent: *\nDisallow: /api/\nSitemap: '+site+'/sitemap.xml\n').toString('base64')]
files['/sitemap.xml']=['application/xml',Buffer.from('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+site+'/</loc></url></urlset>').toString('base64')]
for(const f of readdirSync(input,{recursive:true,withFileTypes:true})){
 if(!f.isFile())continue
 const path=resolve(f.parentPath,f.name)
 const type=types[extname(path)]
 if(!type)throw new Error('Unexpected public file '+path)
 files[path.slice(input.length)]=[type,readFileSync(path).toString('base64')]
}
if(!files['/data/overview.bin']||!files['/data/explore.bin'])throw new Error('Run export_public.py first')
const index=files['/index.html']
index[1]=Buffer.from(Buffer.from(index[1],'base64').toString().replace('</head>', '<link rel="canonical" href="'+site+'/"><meta property="og:image" content="'+site+'/icon512.png"></head>')).toString('base64')
const events=[]
for(const key of Object.keys(files).filter(k=>/^\/data\/events-\d+\.bin$/.test(k))){
 const group=JSON.parse(gunzipSync(readFileSync(input+key)))
 for(const {item} of Object.values(group))if(fixtures.some(f=>f.day===item.day))events.push(item)
}
const cards=fixtures.map(({day,ids,url})=>{
 const bout=events.filter(e=>e.day===day).flatMap(e=>e.fights).find(f=>ids.every(id=>f.ids.includes(id)))
 return {day,ids,url,winner:bout?.ids[bout.outcomes.indexOf('W')]||null}
})
mkdirSync(output,{recursive:true})
writeFileSync(output+'/index.js',readFileSync(base+'/worker.mjs','utf8').replace('/*CARDS*/[]',()=>JSON.stringify(cards)).replace('/*ASSETS*/{}',()=>JSON.stringify(files)))
