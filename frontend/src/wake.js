// Bound local audio to one short utterance. Discard quiet frames except pre-roll.
export function phraseGate(emit){
 let frames=[],active=false,quiet=0
 return frame=>{
   let sum=0,squares=0
   for(const x of frame){sum+=x;squares+=x*x}
   const sound=squares/frame.length-(sum/frame.length)**2>160**2
   frames.push(frame)
   if(!active&&!sound){
     if(frames.length>10)frames.shift()
     return
   }
   active=true
   quiet=sound?0:quiet+1
   if(quiet>=22||frames.length>=160){
     const batch=frames
     frames=[];active=false;quiet=0
     emit(batch)
   }
 }
}

export function releaseHands(session,recording,stopGreeting){
 clearTimeout(session.timer)
 session.controller.abort()
 if(recording){
   recording.cancelled=true
   recording.stop?.()
   recording.release?.()
   recording.audio?.stop()
 }
 if(session.greeting)stopGreeting()
}

export function offPhrase(text){
 return /^(?:turn off athena|athena turn off)$/.test(text.toLowerCase().replace(/[^a-z]+/g,' ').trim())
}

// A reply is interruptible. A draft or a question being recorded belongs to the user.
export function canWake({settings,listening,uploading,input,recording,greeting,hidden}){
 return !(settings||listening||uploading||input.trim()||recording||greeting||hidden)
}

export function beginWake(session,interrupt,greet,listen){
 if(session.blocked()||session.greeting||session.controller.signal.aborted)return
 interrupt()
 const token=Symbol('greeting')
 session.greeting=token
 greet(()=>{
   if(session.controller.signal.aborted||session.greeting!==token)return
   clearTimeout(session.timer)
   session.greeting=false
   listen()
 })
}

export async function standby(api,captureURL,session,onCommand,onError){
 const signal=session.controller.signal
 async function detect(frames){
   const response=await fetch(api+'/api/speech/wake',{method:'POST',
     body:new Blob(frames,{type:'application/octet-stream'}),
     signal:AbortSignal.any([signal,AbortSignal.timeout(8000)])})
   if(!response.ok)throw Error('Restart FastAPI and check the local wake model.')
   return (await response.json()).command
 }
 const context=new AudioContext({sampleRate:16000})
 let stream,node
 const close=()=>{
   session.question=null
   if(node){node.port.onmessage=null;node.disconnect()}
   stream?.getTracks().forEach(t=>t.stop())
   context.close().catch(()=>{})
 }
 signal.addEventListener('abort',close,{once:true})
 await context.resume()
 if(signal.aborted)return
 stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true}})
 if(signal.aborted){stream.getTracks().forEach(t=>t.stop());return}
 session.stream=stream
 stream.getAudioTracks()[0].onended=()=>{if(!signal.aborted)onError('Microphone disconnected.')}
 await Promise.all([detect([]),context.audioWorklet.addModule(captureURL)])
 if(signal.aborted)return
 node=new AudioWorkletNode(context,'athena-capture')
 let timeouts=0
 const gate=phraseGate(async frames=>{
   const blocked=session.blocked()
   const turn=session.turn
   try{
     const command=await detect(frames)
     timeouts=0
     if(!signal.aborted&&command&&(command==='off'||(!blocked&&turn===session.turn)))onCommand(command)
   }catch(e){
     if(signal.aborted||turn!==session.turn)return
     if(e.name==='TimeoutError'){
       // Drop this expired phrase. Never replay a stale command on a new turn.
       if(++timeouts<3)return
       onError('Hands-free paused after repeated delays. Enable it again or use Mic.')
     }else onError(e.message)
   }
 })
 node.port.onmessage=event=>{
   session.question?.(event)
   gate(event.data)
 }
 context.createMediaStreamSource(stream).connect(node)
 node.connect(context.destination)
}
