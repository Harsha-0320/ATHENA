import test from 'node:test'
import assert from 'node:assert/strict'
import {record} from './microphone.js'
import {standby} from './wake.js'

test('two hands-free questions share one worklet, then release on shutdown',async t=>{
  let opens=0, stops=0, transcripts=0, port, delayWake=false
  const track={stop(){stops++}}
  const stream={getAudioTracks:()=>[track],getTracks:()=>[track]}
  const mock=(obj,key,value)=>{
    const old=Object.getOwnPropertyDescriptor(obj,key)
    Object.defineProperty(obj,key,{value,configurable:true})
    t.after(()=>old?Object.defineProperty(obj,key,old):delete obj[key])
  }
  mock(globalThis,'window',globalThis)
  mock(navigator,'mediaDevices',{getUserMedia:async()=>stream})
  mock(globalThis,'AudioContext',class {
    constructor(){opens++}
    audioWorklet={addModule:async()=>{}}
    async resume(){}
    async close(){}
    createMediaStreamSource(){return {connect(){}}}
  })
  mock(globalThis,'AudioWorkletNode',class {
    constructor(){port=this.port={}}
    connect(){}
    disconnect(){}
  })
  mock(globalThis,'fetch',async url=>{
    if(delayWake&&url.endsWith('/wake'))throw new DOMException('signal timed out','TimeoutError')
    const result=url.includes('transcribe?')?{text:'question '+(++transcripts)}:{}
    return {ok:true,json:async()=>result}
  })
  const w={controller:new AbortController(),blocked:()=>true}
  const errors=[]
  await standby('','',w,assert.fail,message=>errors.push(message))
  const feed=n=>port.onmessage({data:Int16Array.from({length:320},(_,i)=>i%2?n:-n)})
  for(const i of [1,2]){
    const result=record('',{standby:w},()=>{})
    assert.equal(typeof w.question,'function')
    for(let j=0;j<12;j++)feed(0)
    for(let j=0;j<30;j++)feed(800)
    for(let j=0;j<150;j++)feed(0)
    assert.equal(await result,'question '+i)
    assert.equal(w.question,null)
    assert.equal(stops,0)
  }
  const silent=record('',{standby:w},()=>{})
  for(let j=0;j<150;j++)feed(0)
  await assert.rejects(silent,/No speech detected/)
  assert.equal(transcripts,2)
  const phrase=async()=>{
    feed(800)
    for(let j=0;j<22;j++)feed(0)
    await new Promise(resolve=>setImmediate(resolve))
  }
  delayWake=true
  await phrase()
  await phrase()
  assert.deepEqual(errors,[])
  assert.equal(stops,0)
  delayWake=false
  await phrase()
  delayWake=true
  await phrase()
  await phrase()
  assert.deepEqual(errors,[])
  await phrase()
  assert.equal(errors.length,1)
  assert.match(errors[0],/Hands-free paused/)
  w.controller.abort()
  assert.equal(port.onmessage,null)
  assert.equal(stops,1)
  assert.equal(opens,1)
})
