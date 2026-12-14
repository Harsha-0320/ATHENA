export function favoriteFor(language) {
  const choices={en:['af_heart','am_michael'],hi:['hf_alpha','hm_omega','espeak-hi'],mr:['mms','espeak-mr']}
  try{
    const id=JSON.parse(localStorage.getItem('athena-lab-picks'))?.[language]
    return choices[language]?.includes(id)?id:null
  }catch{return null}
}

export function localVoice(choice){
  if(choice?.voice==='athena:am_michael')return 'am_michael'
  if(choice?.voice==='athena:af_heart')return 'af_heart'
  return null
}

// Create during Send so the browser can authorize playback before tokens arrive.
export function offlinePlayer(api, language, report, selection=null) {
  const context = new AudioContext()
  const controller = new AbortController()
  const {signal} = controller
  const ready = context.resume().catch(()=>false)
  function stop(){
    if(signal.aborted)return
    queue.length=0
    buffered=null
    controller.abort()
    context.close().catch(()=>{})
    report(false,'')
  }
  const voice=selection?.startsWith('espeak-')?undefined:selection||undefined
  // One playing buffer, one in preparation. Never advance on a failed request.
  const queue=[]
  let playing=false, preparing=false, buffered=null
  function pump(){
    if(signal.aborted)return
    if(!playing && buffered){
      const {buffer,prefs,finished}=buffered
      buffered=null
      const source=context.createBufferSource()
      source.buffer=buffer
      if(voice==='mms')source.playbackRate.value={Slow:0.85,Medium:1,Fast:1.2}[prefs.pace]
      source.connect(context.destination)
      playing=true
      source.onended=()=>{
        if(signal.aborted)return
        playing=false
        finished()
        if(!buffered&&!queue.length&&!preparing)report(false,'')
        pump()
      }
      report(true,'Speaking')
      source.start()
    }
    if(preparing||buffered||!queue.length)return
    preparing=true
    if(!playing)report(false,'Preparing local voice…')
    const job=queue.shift()
    job.started=prepare(job)
  }

  async function prepare(job){
    const {text,prefs}=job
    try{
      const response=await fetch(api+'/api/speech',{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({language,text,pace:prefs.pace,voice}),signal
      })
      if(!response.ok)throw Error()
      const buffer=await context.decodeAudioData(await response.arrayBuffer())
      await ready
      if(signal.aborted)return
      if(context.state!=='running')throw Error()
      buffered={...job,buffer}
      preparing=false
      pump()
    }catch{
      if(signal.aborted)return
      stop()
      report(false,'Local speech failed. Check browser sound permissions and restart FastAPI.')
    }
  }

  function enqueue(text,prefs,finished=()=>{}){
    if(signal.aborted)return
    while(voice&&text.length>220){
      const start=text.lastIndexOf(' ',220)
      const end=start>0?start:220
      queue.push({text:text.slice(0,end),prefs,finished:()=>{}})
      text=text.slice(end).trimStart()
    }
    const job={text,prefs,finished}
    queue.push(job)
    pump()
    return job.started
  }
  return {play:enqueue,enqueue,stop}
}
