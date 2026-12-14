import test from 'node:test'
import assert from 'node:assert/strict'
import {createPreview} from './preview.js'

const local = {voiceURI:'local', name:'Zira', lang:'en-US', localService:true}
const remote = {voiceURI:'remote', name:'Online', lang:'en-IN'}
function setup(voices = [remote, local]) {
  const synth = {paused:true, resume(){this.paused=false}, getVoices:()=>voices,
    speak(u){this.u=u}, cancel(){this.u.onerror({error:'canceled'})}}
  const preview = createPreview(synth, class {}, (playing,msg)=>{synth.status={playing,msg}})
  return {synth, ...preview}
}
test('default uses available local English and resumes',()=>{
  const {synth,play,stop}=setup()
  play('hello',{identity:'Female',pace:'Slow'})
  assert.equal(synth.paused,false)
  assert.equal(synth.u.voice,local)
  assert.equal(synth.u.rate,.65)
  assert.equal(synth.u.pitch,1)
  synth.u.onstart()
  assert.ok(synth.status.playing)
  stop()
  assert.equal(synth.status.msg,'')
})
test('selected voice fails over once and ignores stale events',()=>{
  const {synth,play}=setup()
  play('hello',{voice:'remote'})
  const first=synth.u
  assert.equal(first.voice,remote)
  first.onerror({error:'network'})
  first.onend()
  assert.equal(synth.u.voice,local)
  synth.u.onerror({error:'audio-busy'})
  assert.match(synth.status.msg,/audio-busy/)
})
test('empty list permits browser default',()=>{
  const {synth,play}=setup([])
  play('hello',{})
  assert.equal(synth.u.lang,undefined)
  synth.u.onstart()
  synth.u.onend()
  assert.match(synth.status.msg,/finished/)
})
test('identity and pace apply to successive utterances',()=>{
  const david = {...local, name:'Microsoft David Desktop', voiceURI:'david'}
  const hazel = {...local, name:'Microsoft Hazel Desktop', voiceURI:'hazel'}
  const {synth,play,stop}=setup([local,david,hazel])
  for(const [identity,pace,voice,rate] of [
    ['Male','Slow',david,.65],['Female','Medium',local,1.25],['Neutral','Fast',hazel,1.6]
  ]) {
    play('reply',{identity,pace})
    assert.equal(synth.u.voice,voice)
    assert.equal(synth.u.rate,rate)
  }
  stop()
})

test('browser speech hints Java without changing JavaScript',()=>{
 const synth={getVoices:()=>[local],cancel(){},speak(u){this.value=u.text}}
 const player=createPreview(synth,class{constructor(text){this.text=text}},()=>{})
 player.play('Java Spring Boot and JavaScript',{identity:'Female'})
 assert.equal(synth.value,'Jahvah Spring Boot and JavaScript')
 player.stop()
})
