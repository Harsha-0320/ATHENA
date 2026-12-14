import test from 'node:test'
import assert from 'node:assert/strict'
import {readReply, narration} from './reply.js'

function response(...parts) {
  return new Response(new ReadableStream({start(c){
    for(const part of parts) c.enqueue(new TextEncoder().encode(part))
    c.close()
  }}), {headers:{'content-type':'application/x-ndjson'}})
}

test('split and combined lines render progressively', async()=>{
  const updates=[]
  const result=await readReply(response('{"te','xt":"Hi."}\n{"text":" Why?"}\n{"done":true}\n'),t=>updates.push(t))
  assert.deepEqual(updates,['Hi.','Hi. Why?'])
  assert.equal(result.reply,'Hi. Why?')
})

test('interruption never commits partial text',async()=>{
  await assert.rejects(readReply(response('{"text":"Hi"}\n'),()=>{}))
  const result=await readReply(response('{"error":"busy"}\n'),()=>{})
  assert.equal(result.detail,'busy')
})

test('sentence playback waits for audio completion and honors stop',()=>{
  const spoken=[]
  let finish
  const audio=narration({play(t,p,f){spoken.push(t);finish=f},stop(){}},{})
  audio.push('One. Tw')
  audio.push('One. Two. Three')
  assert.deepEqual(spoken,['One.'])
  finish()
  assert.deepEqual(spoken,['One.','Two.'])
  audio.stop()
  audio.push('One. Two. Three.',true)
  finish()
  assert.equal(spoken.length,2)
})

test('stopping before the first chunk suppresses all delayed speech',()=>{
  let calls=0
  const audio=narration({play(){calls++},stop(){}},{})
  audio.stop()
  audio.push('Delayed. More')
  audio.push('Delayed. More.',true)
  assert.equal(calls,0)
})
import {spokenText,boundary} from './pronunciation.js'

test('technical names and formatting are prepared for speech',()=>{
  assert.equal(spokenText('### **JdbcTemplate** and MySQL'), 'J D B C Template and My S Q L')
  assert.equal(spokenText('Use C++, C#, Node.js or FastAPI.'),'Use C plus plus, C sharp, Node dot J S or Fast A P I.')
  assert.equal(spokenText('**Spring Boot** → JDBC'), 'Spring Boot then J D B C')
})
test('abbreviations and decimal values stay together',()=>{
  const phrase='Try e.g. version 3.14.'
  assert.equal(boundary(phrase+' Next',false),phrase.length)
  assert.equal(boundary('Dr. Rao',false),0)
})
test('streamed technical words and final lines play exactly once',()=>{
  const spoken=[]
  const audio=narration({play(t,p,end){spoken.push(t);end()},stop(){}},{})
  audio.push('  ### Spring Boot\nUse Jdbc')
  audio.push('  ### Spring Boot\nUse JdbcTemplate. Nex')
  audio.push('### Spring Boot\nUse JdbcTemplate. Next: SQL.',true)
  assert.deepEqual(spoken,['Spring Boot','Use J D B C Template.','Next: S Q L.'])
})

test('Java framework names keep JavaScript intact',()=>{
  assert.equal(spokenText('Java SpringBoot and Spring Initializr'), 'Java, Spring Boot and Spring Initializer')
  assert.equal(spokenText('JavaScript'), 'JavaScript')
})

test('numbered heading starts early and the rest of the point follows exactly once',()=>{
  const spoken=[]
  const audio=narration({play(t,p,end){spoken.push(t);end()},stop(){}},{})
  audio.push('1. **Gather requirements:** Collect')
  assert.deepEqual(spoken,['Point 1, Gather requirements:'])
  audio.push('1. **Gather requirements:** Collect evidence.\n2. Review',true)
  assert.deepEqual(spoken,['Point 1, Gather requirements:','Collect evidence.','Point 2, Review'])
})

test('streamed document retains original citation excerpts',async()=>{
 const data=await readReply(response('{"text":"Lesson."}\n{"done":true,"sources":[{"page":2,"text":"Source"}]}\n'),()=>{})
 assert.deepEqual(data.sources,[{page:2,text:'Source'}])
})

test('streamed words immediately after commas and stops stay in order',()=>{
 const lines=[]
 const audio=narration({enqueue:t=>lines.push(t),stop(){}},{})
 const text='First, select a column. Next, filter rows. Finally, check results.'
 for(let i=1;i<=text.length;i++)audio.push(text.slice(0,i))
 audio.push(text,true)
 assert.equal(lines.join(' '),text)
})

test('long opening clause starts before the next phrase and preserves its first word',()=>{
 const samples=[]
 const audio=narration({enqueue:t=>samples.push(t),stop(){}},{})
 const first='When you group the students by their department,'
 audio.push(first+' compare')
 assert.deepEqual(samples,[first])
 audio.push(first+' compare the scores.',true)
 assert.deepEqual(samples,[first,'compare the scores.'])
})

test('streamed adaptive lesson keeps server evidence outside speech',async()=>{
 const lesson={topic:'DataFrame',target:'GroupBy',percent:15,count:1,state:'review'}
 const spoken=[]
 const data=await readReply(response('{"text":"Lesson."}\n',JSON.stringify({done:true,lesson})+'\n'),text=>spoken.push(text))
 assert.deepEqual(data.lesson,lesson)
 assert.deepEqual(spoken,['Lesson.'])
})
