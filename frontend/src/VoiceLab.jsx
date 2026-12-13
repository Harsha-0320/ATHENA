import React,{useEffect,useRef,useState} from 'react'
import './voice-lab.css'

const names={
 af_heart:'Kokoro · Heart', am_michael:'Kokoro · Michael',
 hf_alpha:'Kokoro · Alpha', hm_omega:'Kokoro · Omega',
 mms:'Meta MMS · Marathi','espeak-hi':'eSpeak NG · Baseline','espeak-mr':'eSpeak NG · Baseline'
}


function Comparison({muted,stopAudio}){
 const [clips,setClips]=useState([])
 const [error,setError]=useState('')
 const lang='en'
 const [favorites,setFavorites]=useState(()=>{
   try{return JSON.parse(localStorage.getItem('athena-lab-picks'))||{}}catch{return {}}
 })
 const player=useRef(null)
 const rows=clips.filter(c=>c.lang===lang)
 function stop(){
   player.current?.pause()
   player.current=null
 }
 useEffect(()=>{
   const abort=new AbortController()
   fetch('/voice-lab/clips.json',{signal:abort.signal}).then(r=>r.json()).then(setClips)
     .catch(()=>{if(!abort.signal.aborted)setError('Voice samples unavailable. Run the Voice Lab builder.')})
   const key=e=>{if(e.key==='Escape')stop()}
   const visibility=()=>{if(document.hidden)stop()}
   window.addEventListener('keydown',key)
   document.addEventListener('visibilitychange',visibility)
   return ()=>{
     abort.abort()
     stop()
     window.removeEventListener('keydown',key)
     document.removeEventListener('visibilitychange',visibility)
   }
 },[])
 useEffect(()=>{if(muted)stop()},[muted])
 function pick(id){
   const choices={...favorites,[lang]:favorites[lang]===id?null:id}
   setFavorites(choices)
   try{localStorage.setItem('athena-lab-picks',JSON.stringify(choices))}
   catch{setError('Favorites are available only until you close this panel.')}
 }
 return <>
   <p>Compare the same sentence. Your favorite becomes the live voice for that language on this browser. Unstar it to restore the default voice.</p>

   <p lang={lang}>{rows[0]?.text}</p>
   {muted&&<p>Unmute ATHENA to listen.</p>}
   {rows.map(c=><section key={c.id}>
      <strong>{names[c.id]}</strong>
      {!muted&&<audio controls preload="none" aria-label={names[c.id]} src={'/voice-lab/'+c.id+'.wav'}
        onPlay={event=>{
          if(player.current!==event.currentTarget)stop()
          stopAudio()
          player.current=event.currentTarget
        }}/>}
      <div className="lab-meta"><span>{c.duration}s clip<br/>{c.seconds}s to generate</span>
      <button aria-pressed={favorites[lang]===c.id} className={favorites[lang]===c.id?'selected':''}
        onClick={()=>pick(c.id)}>{favorites[lang]===c.id?'★ Favorite':'☆ Favorite'}</button></div>
   </section>)}
   <small>CPU measurements exclude model loading. Clips are prerecorded. MMS is for noncommercial research.</small>
   {error&&<p role="alert">{error}</p>}
 </>
}

export function VoiceLab({muted,stopAudio}){
 const [open,setOpen]=useState(false)
 return <div className="voice-lab">
   <button className="full" aria-expanded={open} onClick={()=>{stopAudio();setOpen(!open)}}>
     {open?'Close Voice Lab':'Open Voice Lab'}</button>
   {open&&<Comparison muted={muted} stopAudio={stopAudio}/>}
 </div>
}
