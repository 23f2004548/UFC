import test from "node:test"
import assert from "node:assert/strict"
import {date,duration,score,winner} from "../app/fighter.js"
test("UFC records include no contests separately",()=>assert.equal(score({W:22,L:1,D:0,NC:1}),"22–1–0 · 1 NC"))
test("missing control time differs from zero",()=>{
assert.equal(duration(null),"—")
assert.equal(duration(0),"0:00")
assert.equal(duration(61),"1:01")
})
test("draws and no contests have no winner",()=>{
assert.equal(winner({outcomes:["D","D"]}),"Draw")
assert.equal(winner({outcomes:["NC","NC"]}),"No contest")
})
test("keep calendar day",()=>assert.equal(date("2026-12-12"),"12 Dec 2026"))
