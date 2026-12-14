import test from 'node:test'
import assert from 'node:assert/strict'
import {silenceTimer} from './silence.js'

function setup(){
  let now=0,deadline,callback
  const calls=[]
  const gate=silenceTimer(value=>calls.push(value),{
    setTimeout(fn,delay){deadline=now+delay;callback=fn},
    clearTimeout(){callback=null}
  })
  return {calls,gate,advance(ms){
    now+=ms
    if(callback && now>=deadline){const fn=callback;callback=null;fn()}
  }}
}
const tone=level=>Int16Array.from({length:320},(_,i)=>Math.round(level*Math.sin(i*Math.PI/8)))
const loud=tone(1100)
test('silence and isolated click stop after three seconds',()=>{
  const {gate,calls,advance}=setup()
  advance(2000)
  gate.observe(loud)
  gate.observe(new Int16Array(320))
  advance(999)
  assert.deepEqual(calls,[])
  advance(1)
  assert.deepEqual(calls,[false])
})
test('speech restarts countdown and preserves recorded input',()=>{
  const {gate,calls,advance}=setup()
  advance(1800)
  for(let i=0;i<5;i++)gate.observe(tone(i%2?650:1200))
  advance(2999)
  assert.deepEqual(calls,[])
  advance(1)
  assert.deepEqual(calls,[true])
})
test('manual stop cancels timeout',()=>{
  const {gate,calls,advance}=setup()
  gate.cancel()
  advance(30000)
  assert.deepEqual(calls,[])
})

test('steady noise above the old threshold cannot hold a second turn open',()=>{
 for(let turn=0;turn<2;turn++){
   const {gate,calls,advance}=setup()
   for(let i=0;i<30;i++)gate.observe(tone(i%2?650:1300))
   for(let i=0;i<170;i++)gate.observe(tone(340+i%9))
   assert.deepEqual(calls,[true])
   advance(5000)
   assert.equal(calls.length,1)
 }
})
test('steady fan alone times out without triggering a command',()=>{
 const {gate,calls}=setup()
 for(let i=0;i<150;i++)gate.observe(tone(550+i%10))
 assert.deepEqual(calls,[false])
})
test('speech resuming near cutoff preserves both parts',()=>{
 const {gate,calls}=setup()
 for(let j=0;j<2;j++){
   for(let i=0;i<20;i++)gate.observe(tone(i%2?600:1200))
   for(let i=0;i<140;i++)gate.observe(tone(0))
   assert.deepEqual(calls,[])
 }
 for(let i=0;i<10;i++)gate.observe(tone(0))
 assert.deepEqual(calls,[true])
})

import {speechGate} from './speechGate.js'
test('local detector handles rolling frame offsets, quiet tails and disconnected probes',async()=>{
 const tick=()=>new Promise(resolve=>setImmediate(resolve))
 const detector=speechGate(async frames=>frames[0])
 detector.observe(Array(105).fill(60))
 await tick()
 assert.deepEqual(detector.status(105),{last:75,quiet:30})
 detector.observe(Array(120).fill(0))
 await tick()
 assert.deepEqual(detector.status(120),{last:75,quiet:45})
 assert.equal(detector.status(150),null)
 const offline=speechGate(async()=>{throw Error('offline')})
 offline.observe(Array(30));await tick()
 assert.equal(offline.status(30),null)
})
