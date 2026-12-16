import test from 'node:test'
import assert from 'node:assert/strict'
import {phraseGate,offPhrase,beginWake,canWake,releaseHands} from './wake.js'

test('hands-free shutdown releases the listener without stopping reply audio',()=>{
 const w={controller:new AbortController()}
 releaseHands(w,null,()=>assert.fail('reply stopped'))
 assert.ok(w.controller.signal.aborted)
 let stops=0
 releaseHands({controller:new AbortController(),greeting:true},null,()=>stops++)
 assert.equal(stops,1)
})

test('wake interrupts streaming and playback before greeting, then listens once',()=>{
 const state={input:'',busy:true,speaking:true}
 const w={controller:new AbortController(),blocked:()=>!canWake(state)}
 const calls=[]
 let finish
 const start=()=>beginWake(w,()=>calls.push('interrupt'),ready=>{
   calls.push('greet')
   finish=ready
 },()=>calls.push('listen'))
 start()
 start()
 assert.deepEqual(calls,['interrupt','greet'])
 finish()
 finish()
 assert.deepEqual(calls,['interrupt','greet','listen'])
 const stale=finish
 start()
 stale()
 finish()
 assert.deepEqual(calls,['interrupt','greet','listen','interrupt','greet','listen'])
 start()
 w.controller.abort()
 finish()
 assert.equal(calls.at(-1),'greet')
})

test('wake never overrides a draft, active capture or hidden tab',()=>{
 for(const key of ['settings','listening','uploading','recording','hidden','greeting']){
   assert.equal(canWake({input:'',[key]:true}),false)
 }
 assert.equal(canWake({input:'my draft'}),false)
})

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
