import test from 'node:test'
import assert from 'node:assert/strict'
import {phraseGate,offPhrase} from './wake.js'

test('ignore silence and constant bias, bound speech and reset after pauses',()=>{
 const batches=[]
 const feed=phraseGate(frames=>batches.push(frames.length))
 const noise=new Int16Array(320).fill(1500)
 const speech=noise.map((x,i)=>i%2?x:-x)
 for(let i=0;i<500;i++)feed(noise)
 assert.deepEqual(batches,[])
 for(let i=0;i<25;i++)feed(speech)
 for(let i=0;i<22;i++)feed(noise)
 for(let i=0;i<320;i++)feed(speech)
 assert.deepEqual(batches,[57,160,160])
})

test('reserve only standalone shutdown commands',()=>{
 for(const phrase of ['Turn off Athena.', 'ATHENA, turn off!'])assert.ok(offPhrase(phrase))
 for(const phrase of ['How do I turn off Athena?', 'turn off', 'Athena'])assert.ok(!offPhrase(phrase))
})
