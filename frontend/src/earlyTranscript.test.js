import test from 'node:test'
import assert from 'node:assert/strict'
import {earlyTranscript} from './earlyTranscript.js'
import {localVoice} from './offlinePlayer.js'

test('quiet tail overlaps decoding and does not duplicate a command',async()=>{
 const requests=[]
 const t=earlyTranscript(async frames=>{requests.push(frames.length);return 'first'})
 const frames=Array(200)
 t.observe(frames,0)
 t.observe(frames,161)
 assert.deepEqual(requests,[])
 t.observe(frames,160)
 t.observe(Array(300),160)
 assert.deepEqual(requests,[185])
 assert.equal(await t.finish(Array(310),160),'first')
 assert.equal(requests.length,1)
})
test('resumed speech discards the provisional transcript including a failed decode',async()=>{
 for(const fail of [true,false]){
   const t=earlyTranscript(async frames=>{
     if(frames.length===125){if(fail)throw Error('partial');return 'half'}
     return 'full'
   })
   t.observe(Array(140),100)
   assert.equal(await t.finish(Array(350),200),'full')
 }
})
test('saved speaker takes precedence over browser lab picks',()=>{
 assert.equal(localVoice({voice:'athena:am_michael'}),'am_michael')
 assert.equal(localVoice({voice:'athena:af_heart'}),'af_heart')
 assert.equal(localVoice({voice:'browser-speaker'}),null)
})
