import {test} from 'node:test'
import assert from 'node:assert/strict'
import {offlinePlayer} from './offlinePlayer.js'

test('offline narration uses selected language and pace, respects cancellation',async t=>{
 const calls=[]
 let starts=0,finished=0
 const original=globalThis.AudioContext
 t.after(()=>{globalThis.AudioContext=original})
 globalThis.AudioContext=class {
   state='running'
   async resume(){}
   async close(){}
   async decodeAudioData(){return {}}
   createBufferSource(){return {connect(){},start(){starts++;this.onended()}}}
 }
 t.mock.method(globalThis,'fetch',async(url,options)=>{
   calls.push(JSON.parse(options.body))
   return new Response(new Uint8Array([1]))
 })
 for(const lang of ['hi','mr']){
   const player=offlinePlayer('',lang,()=>{})
   await player.play('test',{pace:'Fast'},()=>finished++)
   assert.deepEqual(calls.at(-1),{text:'test',pace:'Fast',language:lang})
   const delayed=player.play('late',{pace:'Slow'},()=>finished++)
   player.stop()
   await delayed
 }
 assert.equal(starts,2)
 assert.equal(finished,2)
})

import {favoriteFor} from './offlinePlayer.js'
test('existing browser favorites select only matching voices', t=>{
 const old=globalThis.localStorage
 t.after(()=>{globalThis.localStorage=old})
 globalThis.localStorage={getItem:key=>key==='athena-lab-picks'?JSON.stringify({en:'am_michael',hi:'hf_alpha',mr:'mms'}):null}
 assert.deepEqual(['en','hi','mr'].map(favoriteFor),['am_michael','hf_alpha','mms'])
 globalThis.localStorage.getItem=()=>'{"en":"mms"}'
 assert.equal(favoriteFor('en'),null)
})

import {narration} from './reply.js'
test('document points prefetch one ahead, play in order and cancel silently',async t=>{
 const old=globalThis.AudioContext
 t.after(()=>{globalThis.AudioContext=old})
 const requests=[],starts=[],states=[]
 const tick=()=>new Promise(resolve=>setImmediate(resolve))
 globalThis.AudioContext=class {
   state='running'
   async resume(){}
   async close(){}
   async decodeAudioData(bytes){return new TextDecoder().decode(bytes)}
   createBufferSource(){return {connect(){},start(){starts.push(this)}}}
 }
 t.mock.method(globalThis,'fetch',async(url,opts)=>{
   const {text}=JSON.parse(opts.body)
   requests.push(text)
   return new Response(text)
 })
 const player=offlinePlayer('','en',(active,msg)=>states.push(msg),'af_heart')
 const audio=narration(player,{pace:'Medium'})
 const line='1. **Read the brief**\n2) Collect evidence.\n- Check every detail\n'
 const tail='Long passage '.repeat(35).trim()
 const answer=line+tail
 for(let i=1;i<=answer.length;i+=7)audio.push(answer.slice(0,i))
 audio.push(answer,true)
 await tick()
 assert.deepEqual(requests,['Point 1, Read the brief','Point 2, Collect evidence.'])
 assert.equal(starts.length,1)
 for(let i=0;i<starts.length;i++){
   starts[i].onended()
   await tick()
 }
 assert.deepEqual(starts.map(s=>s.buffer),requests)
 assert.equal(requests.slice(2).join(' '),'Check every detail '+tail)
 assert.equal(states.filter(s=>s.includes('Preparing')).length,1)
 audio.push(answer+' More. Last.',true)
 await tick()
 const count=starts.length
 audio.stop()
 starts.at(-1).onended()
 await tick()
 assert.equal(starts.length,count)
})
