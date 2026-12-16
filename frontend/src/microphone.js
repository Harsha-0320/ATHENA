import {speechGate} from './speechGate.js'
import {earlyTranscript} from './earlyTranscript.js'
import {silenceTimer} from './silence.js'

export async function record(api, session, notify, language='en', captureURL) {
  if (!navigator.mediaDevices?.getUserMedia || !window.AudioWorkletNode)
    throw Error('Use Chrome or Edge on localhost and allow microphone access.')
  const standby=session.standby
  const context = standby ? null : new AudioContext({sampleRate:16000})
  let stream, timer, node, silence, emptyTimeout=false
  const chunks = []
  let lastSpeech=0
  const gate=speechGate(async frames=>{
    const response=await fetch(api+'/api/speech/activity',{
      method:'POST',body:new Blob(frames,{type:'application/octet-stream'}),signal:AbortSignal.timeout(900)
    })
    if(!response.ok)throw Error()
    return (await response.json()).end
  })
  const transcript=earlyTranscript(parts=>decode(api,language,parts))
  try {
    fetch(api+'/api/transcribe/prepare',{method:'POST'}).catch(()=>{})
    if(!standby){
      await context.resume()
      stream = await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true}})
      session.release=()=>stream.getTracks().forEach(track=>track.stop())
      if(session.cancelled)return ''
      await context.audioWorklet.addModule(captureURL)
      if(session.cancelled)return ''
      node = new AudioWorkletNode(context,'athena-capture')
      context.createMediaStreamSource(stream).connect(node)
      node.connect(context.destination)
    }
    await new Promise(resolve=>{
      session.stop = resolve
      silence=silenceTimer(heard=>{
        emptyTimeout=!heard&&!lastSpeech
        resolve()
      })
      notify('Listening locally · 3 seconds of silence to finish · Escape to cancel')
      if(stream)stream.getAudioTracks()[0].onended = resolve
      const capture = ({data})=>{
        chunks.push(data)
        gate.observe(chunks)
        const state=gate.status(chunks.length)
        const energy=silence.observe(data,state)
        if(state){
          if(state.last)lastSpeech=Math.max(lastSpeech,state.last)
          if(state.quiet>=150){emptyTimeout=!state.last;resolve()}
        }else if(energy)lastSpeech=chunks.length
        transcript.observe(chunks,lastSpeech)
        if(chunks.length >= 1500) resolve()
      }
      if(standby)standby.question=capture
      else node.port.onmessage=capture
      timer = setTimeout(resolve,30000)
    })
  } finally {
    if(standby)standby.question=null
    if(node) node.port.onmessage=null
    silence?.cancel()
    clearTimeout(timer)
    session.stop = null
    stream?.getTracks().forEach(track=>track.stop())
    node?.disconnect()
    notify('Mic off · Processing voice…')
    await context?.close()
  }
  if(session.cancelled)return ''
  if(emptyTimeout||!lastSpeech) throw Error(session.standby?'No speech detected. Say Athena to try again.':emptyTimeout?'Mic turned off after 3 seconds without speech.':'No speech detected.')
  if(chunks.length < 10) throw Error('Recording too short. Press Mic and speak before stopping.')
  notify('Mic off · Transcribing locally…')
  return transcript.finish(chunks,lastSpeech)
}

async function decode(api,language,chunks){
  const response = await fetch(api+'/api/transcribe?language='+language,{
    method:'POST', body:new Blob(chunks,{type:'application/octet-stream'}),
    signal:AbortSignal.timeout(45000)
  })
  if(response.status===404) throw Error('Restart the updated FastAPI backend to enable transcription.')
  const result = await response.json()
  if(!response.ok) throw Error(result.detail || 'Local transcription failed.')
  if(!result.text) throw Error('No speech detected. Check the selected input device and try again.')
  return result.text
}
