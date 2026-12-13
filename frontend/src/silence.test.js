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
const loud=new Int16Array(320).fill(900)
test('silence and isolated click stop after ten seconds',()=>{
  const {gate,calls,advance}=setup()
  advance(9000)
  gate.observe(loud)
  gate.observe(new Int16Array(320))
  advance(999)
  assert.deepEqual(calls,[])
  advance(1)
  assert.deepEqual(calls,[false])
})
test('speech restarts countdown and preserves recorded input',()=>{
  const {gate,calls,advance}=setup()
  advance(8000)
  for(let i=0;i<4;i++)gate.observe(loud)
  advance(9999)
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
