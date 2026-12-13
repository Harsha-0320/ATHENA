import {silenceTimer} from './silence.js'
import captureURL from './capture.js?url&no-inline'

export async function record(api, session, notify, language='en') {
  if (!navigator.mediaDevices?.getUserMedia || !window.AudioWorkletNode)
    throw Error('Use Chrome or Edge on localhost and allow microphone access.')
  const context = new AudioContext({sampleRate:16000})
  let stream, timer, node, silence, emptyTimeout=false
  const chunks = []
  try {
    await context.resume()
    stream = await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true}})
    await context.audioWorklet.addModule(captureURL)
    node = new AudioWorkletNode(context,'athena-capture')
    context.createMediaStreamSource(stream).connect(node)
    node.connect(context.destination)
    await new Promise(resolve=>{
      session.stop = resolve
      silence=silenceTimer(heard=>{
        emptyTimeout=!heard
        resolve()
      })
      notify('Listening locally. Stops after 10 seconds of silence or 30 seconds total.')
      stream.getAudioTracks()[0].onended = resolve
      node.port.onmessage = ({data})=>{
        silence.observe(data)
        chunks.push(data)
        if(chunks.length >= 1500) resolve()
      }
      timer = setTimeout(resolve,30000)
    })
  } finally {
    if(node) node.port.onmessage=null
    silence?.cancel()
    clearTimeout(timer)
    session.stop = null
    stream?.getTracks().forEach(track=>track.stop())
    node?.disconnect()
    await context.close()
  }
  if(emptyTimeout) throw Error('Mic turned off after 10 seconds without speech.')
  if(chunks.length < 10) throw Error('Recording too short. Press Mic and speak before stopping.')
  notify('Transcribing locally…')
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
