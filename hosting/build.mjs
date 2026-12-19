import {readFileSync,writeFileSync,readdirSync,mkdirSync} from "node:fs"
import {extname,resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const base=dirname(fileURLToPath(import.meta.url))
const input=resolve(base,process.env.INPUT_DIR||'../frontend/dist')
const output=resolve(process.argv[2]||'worker')
const types={'.json':'application/json','.woff':'font/woff','.js':'application/javascript','.css':'text/css','.woff2':'font/woff2','.webp':'image/webp','.svg':'image/svg+xml','.png':'image/png','.webmanifest':'application/manifest+json','.html':'text/html; charset=utf-8','.bin':'application/octet-stream'}
const files={}
for(const f of readdirSync(input,{recursive:true,withFileTypes:true})){
 if(!f.isFile())continue
 const path=resolve(f.parentPath,f.name)
 const type=types[extname(path)]
 if(!type)throw new Error('Unexpected public file '+path)
 files[path.slice(input.length)]=[type,readFileSync(path).toString('base64')]
}
if(!files['/data/overview.bin']||!files['/data/explore.bin'])throw new Error('Run export_public.py first')
mkdirSync(output,{recursive:true})
writeFileSync(output+'/index.js',readFileSync(base+'/worker.mjs','utf8').replace('/*ASSETS*/{}',()=>JSON.stringify(files)))
