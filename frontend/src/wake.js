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

export function offPhrase(text){
 return /^(?:turn off athena|athena turn off)$/.test(text.toLowerCase().replace(/[^a-z]+/g,' ').trim())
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
 const gate=phraseGate(async frames=>{
   const blocked=session.blocked()
   try{
     const command=await detect(frames)
     if(!signal.aborted&&command&&(command==='off'||!blocked))onCommand(command)
   }catch(e){if(!signal.aborted)onError(e.message)}
 })
 node.port.onmessage=({data})=>gate(data)
 context.createMediaStreamSource(stream).connect(node)
 node.connect(context.destination)
}
