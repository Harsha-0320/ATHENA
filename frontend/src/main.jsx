import {Learner} from './Learner.jsx'
import {StudyFile} from './StudyFile.jsx'
import {VoiceLab} from './VoiceLab.jsx'
import {offlinePlayer,favoriteFor} from './offlinePlayer.js'
import {Account,accountRequest} from './Account.jsx'

import {Answer} from './Answer.jsx'
import {record} from './microphone.js'
import {readReply,narration} from './reply.js'
import {chooseVoice,createPreview} from './preview.js';
import React,{useState,useEffect,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
const API='http://127.0.0.1:8000';
const defaults={identity:'Female',tone:'Friendly',pace:'Medium',voice:''};
const samples={Friendly:"Hello! I'm Athena. Let's learn something new together.",Professional:'Hello. I am Athena. How may I assist you with your learning objectives?',Strict:'I am Athena. Stay focused. We will work through your weaknesses step by step.',Sarcastic:'Knowledge will not download itself. Fortunately, I am here to help.'};
function App(){
 const [prefs,setPrefs]=useState(()=>{try{return {...defaults,...JSON.parse(localStorage.getItem('athena-prefs')||'{}')}}catch{return defaults}});
 const [saved,setSaved]=useState(()=>prefs.configured ? prefs : null)
 const language='en'
 const [uploading,setUploading]=useState(false)
 const [revision,setRevision]=useState(0)
 const [doc,setDoc]=useState(null)
 const [mode,setMode]=useState('checking')
 const [history,setHistory]=useState([])
 const [voices,setVoices]=useState([]),[online,setOnline]=useState(false),[input,setInput]=useState(''),[messages,setMessages]=useState([]),[busy,setBusy]=useState(false),[listening,setListening]=useState(false),[speaking,setSpeaking]=useState(false),[notice,setNotice]=useState(''),[settings,setSettings]=useState(!saved);
 const activeAudio=useRef(null); const recognition=useRef(null); const end=useRef(null);
 useEffect(()=>{let active=true;const check=()=>fetch(API+'/api/health').then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{if(active){setOnline(true);setMode(data.mode || 'diagnostic')}}).catch(()=>active&&setOnline(false));check();const timer=setInterval(check,5000);return()=>{active=false;clearInterval(timer)}},[]);
 useEffect(()=>{if(!window.speechSynthesis)return;const load=()=>setVoices(window.speechSynthesis.getVoices());load();window.speechSynthesis.addEventListener('voiceschanged',load);return()=>{window.speechSynthesis.removeEventListener('voiceschanged',load);preview.stop()}},[]);
 const [away,setAway]=useState(false)
 useEffect(()=>{
   if(settings||!end.current)return
   const observer=new IntersectionObserver(([entry])=>setAway(entry.boundingClientRect.top>window.innerHeight))
   observer.observe(end.current)
   return ()=>observer.disconnect()
 },[settings])
 function update(key,value){
   stopAudio()
   setPrefs(p=>({...p,[key]:value,...(key==='identity'?{voice:''}:{})}))
 }
 const [user,setUser]=useState(null)
 const [memory,setMemory]=useState('')
 const [saving,setSaving]=useState(false)
 const [saveError,setSaveError]=useState('')
 const pendingWelcome=useRef(false)
 function changeAccount(next){
   pendingWelcome.current=Boolean(next)
   stopAudio()
   setDoc(null)
   setUser(next)
   setMemory(next?.memory||'')
   setHistory([])
   setMessages([])
   setInput('')
   setNotice('')
   setSaveError('')
   let restored=next?.preferences
   if(!next){
     try{restored=JSON.parse(localStorage.getItem('athena-prefs'))}catch{}
   }
   const choice=restored?{...defaults,...restored,configured:true}:null
   setSaved(choice)
   setPrefs(choice||defaults)
   setSettings(!next || !choice)
 }
 async function save(){
   stopAudio()
   const choice={...prefs,configured:true}
   if(user){
     setSaving(true)
     try{
       await accountRequest(API,'profile',{preferences:choice,memory},user.token)
       setUser({...user,memory:memory.trim(),preferences:choice})
       setSaveError('')
     }catch(e){setSaveError(e.message);return}
     finally{setSaving(false)}
   }else try {
     localStorage.setItem('athena-prefs',JSON.stringify(choice))
     setNotice('')
   } catch {setNotice('Preferences apply only to this session.')}
   setSaved(choice)
   setSettings(false)
 }
 const speaker=chooseVoice(voices,prefs)
 const [previewStatus,setPreviewStatus]=useState('')
 const [preview]=useState(()=>createPreview(window.speechSynthesis,window.SpeechSynthesisUtterance,(active,message)=>{
   setSpeaking(active)
   setPreviewStatus(message)
 }))
  const [muted,setMuted]=useState(()=>{
   try{return localStorage.getItem('athena-muted')==='true'}catch{return false}
 })
 function stopAudio(){
   activeAudio.current?.stop()
   activeAudio.current=null
   preview.stop()
 }
 function toggleMute(){
   stopAudio()
   setMuted(!muted)
   try{localStorage.setItem('athena-muted',String(!muted))}catch{}
 }
 const [background,setBackground]=useState(()=>{
   try{return localStorage.getItem('athena-background')==='yes'}catch{return false}
 })
 function canSpeak(){
   return !muted && !document.hidden && !navigator.webdriver &&
     (navigator.userActivation?.isActive ?? true)
 }
 useEffect(()=>{
   const hide=()=>{if(document.hidden&&!background)stopAudio()}
   const key=e=>{if(e.key==='Escape')stopAudio()}
   const sync=e=>{
     if(e.key!=='athena-muted')return
     if(e.newValue==='true')stopAudio()
     setMuted(e.newValue==='true')
   }
   document.addEventListener('visibilitychange',hide)
   window.addEventListener('pagehide',stopAudio)
   window.addEventListener('keydown',key)
   window.addEventListener('storage',sync)
   return ()=>{
     document.removeEventListener('visibilitychange',hide)
     window.removeEventListener('pagehide',stopAudio)
     window.removeEventListener('keydown',key)
     window.removeEventListener('storage',sync)
     stopAudio()
   }
 },[preview,background])
 function localPlayer(lang,id){
   return offlinePlayer(API,lang,(active,message)=>{
     setSpeaking(active)
     setPreviewStatus(message)
   },id)
 }
 function playEnglish(text,choice){
   stopAudio()
   const id=favoriteFor('en')
   if(!id)return preview.play(text,choice)
   try{
     const player=localPlayer('en',id)
     activeAudio.current=player
     player.play(text,choice)
   }catch{setPreviewStatus('Local voice unavailable in this browser.')}
 }
 const request=useRef(null)
 useEffect(()=>{
   if(!pendingWelcome.current || !user || !saved || settings)return
   pendingWelcome.current=false
   if(!canSpeak())return
   const name=user.username.replace(/_+/g,' ').trim() || user.username
   playEnglish('Welcome, '+name+'. How may I help you today?',saved)
 },[user,saved,settings,preview,muted])
 function interrupt(){
   stopAudio()
   if(!request.current)return
   request.current.abort()
   request.current=null
   setBusy(false)
   setMessages(list=>{
     const last=list.at(-1)
     const partial=last.text==='Thinking…'?'Stopped before the first response.':last.text
     return [...list.slice(0,-1),{role:'ATHENA · interrupted',text:partial}]
   })
 }
 async function send(text=input,resume=false){
   const prefix=resume?messages.at(-1).text:''
   text=text.trim()
   if(!text||busy||uploading||listening||settings)return
   stopAudio()
   setBusy(true)
   setNotice('')
   const speakerForLanguage=voices.find(v=>v.localService && v.lang.toLowerCase().split('-')[0]===language)
   const voicePrefs=language==='en'?saved:{...saved,voice:speakerForLanguage?.voiceURI,language}
   let audio=null
   if(canSpeak()){
     try{
       const favorite=favoriteFor(language)
       const player=!favorite&&(language==='en'||speakerForLanguage)
         ?preview:localPlayer(language,favorite)
       audio=narration(player,voicePrefs)
     }catch{setNotice('Audio unavailable in this browser.')}
   }
   activeAudio.current=audio
   if(!resume)setInput('')
   if(!resume)setMessages([...messages,{role:'You',text},{role:'ATHENA',text:'Thinking…'}])
   const show=(reply,role='ATHENA',limited=false,source='Local',sources=[])=>setMessages(m=>[...m.slice(0,-1),{role,text:prefix+reply,limited,source,sources}])
   const controller=new AbortController()
   request.current=controller
   const timeout=setTimeout(()=>controller.abort(),300000)
   let complete=false
   try{
     const r=await fetch(API+(doc?'/api/study/'+doc.id+'/ask':'/api/chat'),{
       method:'POST',headers:{'Content-Type':'application/json',...(doc?{Authorization:'Bearer '+user.token}:{})},
       body:JSON.stringify(doc?{message:text,stream:true}:{message:text,language,preferences:saved,history:resume?history.slice(0,-1):history,continuation:prefix.slice(-12000),stream:true,learning_note:user?.memory||''}),
       signal:controller.signal
     })
     const data=await readReply(r,reply=>{
       if(request.current!==controller)return
       show(reply)
       audio?.push(reply)
     })
     if(request.current!==controller)return
     if(!r.ok||!data.reply){
       setNotice(typeof data.detail==='string'?data.detail:'Check preferences and message length.')
       return
     }
     const ai=data.mode==='ai'
     const clock=data.mode==='clock'
     if(doc&&data.limited)setNotice("Answer reached the model limit. Ask about the remaining points separately.")
     show(data.reply,ai?'ATHENA':data.mode==='retrieval'?'ATHENA · document search':clock?'ATHENA · local clock':'ATHENA · diagnostic',!doc&&data.limited,ai?data.source:null,data.sources)
     if(!doc&&(ai||clock))setHistory(h=>[...(resume?h.slice(0,-1):h),{question:text,answer:(prefix+data.reply).slice(-12000)}].slice(-6))
     complete=true
     audio?.push(data.reply,true)
   }catch(e){
     if(request.current!==controller)return
     setNotice(e.name==='AbortError'?'Response timed out. Try a shorter message.':'Response interrupted. Check FastAPI and try again.')
   }finally{
     if(!complete&&request.current===controller){
       audio?.stop()
       setMessages(messages)
       if(!resume)setInput(text)
     }
     clearTimeout(timeout)
     if(request.current===controller){request.current=null;setBusy(false)}
   }
 }
 const [micReady,setMicReady]=useState(false)
 async function mic(){
   if(listening){recognition.current?.stop?.();return}
   interrupt()
   const session={}
   recognition.current=session
   setListening(true)
   setNotice('Opening microphone…')
   try{
     const text=await record(API,session,message=>{
       setMicReady(Boolean(session.stop))
       setNotice(message)
     },language)
     setInput(old=>[old.trim(),text].filter(Boolean).join(' '))
     setNotice('Transcript ready. Review and press Send.')
   }catch(error){
     const errors={
       NotAllowedError:'Allow microphone access in browser site settings and Windows privacy settings.',
       NotFoundError:'No microphone found. Check Windows input settings.',
       NotReadableError:'Microphone busy or unavailable. Close other recording apps.',
       TypeError:'Cannot reach local transcription. Check FastAPI on port 8000.',
       TimeoutError:'Local transcription timed out. Try a shorter recording.'
     }
     setNotice(errors[error.name] || error.message)
   }finally{
     recognition.current=null
     setMicReady(false)
     setListening(false)
   }
 }
 return <><header><div className="brand">A T H E N A <small> / 02</small></div><button aria-pressed={muted} onClick={toggleMute}>{muted?"Unmute ATHENA":"Mute ATHENA"}</button><div className="status"><span className={online?'dot on':'dot'}/>{online?'Backend online':'Backend offline'}</div>{saved&&<button disabled={uploading||busy||listening||saving} onClick={()=>{
   stopAudio()
   setMemory(user?.memory||'')
   setPrefs(saved)
   setSettings(!settings)
 }}>{settings?'Cancel':'Settings'}</button>}</header><main className={settings?'layout':'layout solo'}><section className="workspace"><div className="eyebrow">ADAPTIVE INTELLIGENCE / ENGLISH</div><div className={'orb-wrap '+(listening||speaking?'active':'')}><div className="ring r1"/><div className="ring r2"/><div className="orb"><span>✦</span></div></div><h1>{settings?'Choose your ATHENA':user?'Welcome, '+user.username:'How may I assist you?'}</h1>
 {settings?<p className="muted center">Select a voice, tone and pace. Preview your choice before starting.</p>:<>
 <p className="center">{favoriteFor(language)||saved.identity} · {saved.pace} · {saved.tone}</p><p className="muted center">{listening?'Listening':speaking?'Speaking':busy?'Responding':'Awaiting your command'} · {!online?'Backend offline':mode==='ai'?'Local AI ready':mode==='diagnostic'?'Diagnostic mode':'Model unavailable'}</p>{user&&<Learner key={user.username} api={API} user={user} revision={revision}/>}<StudyFile onProgress={()=>setRevision(v=>v+1)} stopAudio={stopAudio} pending={uploading} setPending={setUploading} key={user?.username} api={API} user={user} doc={doc} locked={busy||listening||settings} change={next=>{
 if(next&&!muted&&favoriteFor('en')){
   fetch(API+'/api/speech/prepare',{method:'POST'}).catch(()=>{})
 }
 stopAudio();setDoc(next);setInput('');setHistory([]);setMessages([]);setNotice('')
}}/><div className="conversation" aria-live="polite">{messages.length===0&&<p className="muted">{doc?'Ask about your document. Each question is independent.':mode==='ai'?'Ask a question. ATHENA uses up to six recent exchanges for context.':'Check the backend status before starting a conversation.'}</p>}{messages.map((m,i)=><article key={i} className={m.role==='You'?'message user':'message'}><small>{m.role}{m.source&&' · '+m.source}</small><>{m.role==="ATHENA"?<Answer question={messages[i-1]?.text||""} reply={m.text} complete={!busy||i<messages.length-1}/>:<p>{m.text}</p>}</>{m.sources?.map((s,j)=><details key={j}><summary>Source · Page {s.page} · Excerpt {j+1}</summary><p>{s.text}</p></details>)}{m.limited&&i===messages.length-1&&!busy&&<button className="primary" disabled={listening} onClick={()=>send(messages[i-1].text,true)}>Continue answer</button>}</article>)}<div ref={end} style={{height:1}}/></div>{away&&messages.length>0&&<button className="latest" onClick={()=>end.current?.scrollIntoView({block:"center"})}>Jump to latest ↓</button>}{messages.length>0&&<button disabled={uploading||busy||listening||saving} onClick={()=>{stopAudio();setHistory([]);setMessages([]);setInput('');setNotice('')}}>Clear conversation</button>}<form onSubmit={e=>{e.preventDefault();send()}} className="composer"><button type="button" disabled={uploading||(listening&&!micReady)} onClick={mic} aria-label="Toggle microphone">{listening?(micReady?'Stop mic':'Wait…'):'Mic'}</button><input disabled={busy} aria-label="Message" value={input} onChange={e=>setInput(e.target.value)} placeholder="Enter a command…"/>{busy?<button type="button" className="primary" onClick={interrupt}>Stop reply</button>:<button className="primary" disabled={uploading||listening||!input.trim()}>Send</button>}</form><p role="status" className="muted">{notice}</p><p role="status">{previewStatus}</p>{(previewStatus||(busy&&!muted))&&<button onClick={stopAudio}>Stop audio</button>}</>}</section>{settings&&<aside><div className="eyebrow">PERSONALITY ENGINE</div><Account api={API} user={user} change={changeAccount} memory={memory} setMemory={setMemory} locked={saving}/><h2>Voice settings</h2><VoiceLab muted={muted} stopAudio={stopAudio}/>
<label><input type="checkbox" checked={background} onChange={e=>{
 const enabled=e.target.checked
 setBackground(enabled)
 try{localStorage.setItem('athena-background',enabled?'yes':'no')}catch{}
}}/> Keep speaking when I switch tabs</label>
<p className="muted tiny">Applies immediately on this browser. Only replies you start here can continue.</p><p className="muted">Choose your preferred communication style.</p>{[['identity','Voice identity',['Male','Female','Neutral']],['tone','Tone',['Friendly','Professional','Strict','Sarcastic']],['pace','Voice pace',['Slow','Medium','Fast']]].map(([key,label,opts])=><fieldset key={key}><legend>{label}</legend><div className="choices">{opts.map(o=><button key={o} aria-pressed={prefs[key]===o} className={prefs[key]===o?'selected':''} onClick={()=>update(key,o)}>{o}</button>)}</div></fieldset>)}<label htmlFor="voice">Installed browser voice</label><select id="voice" value={prefs.voice} onChange={e=>update('voice',e.target.value)}><option value="">Automatic — {chooseVoice(voices,{...prefs,voice:''}).voice?.name || 'browser default'}</option>{voices.filter(v=>/^en\b/i.test(v.lang)).map(v=><option key={v.voiceURI} value={v.voiceURI}>{v.name} ({v.lang})</option>)}</select><p className="muted tiny">{prefs.voice?'Manual speaker overrides automatic selection.':speaker.approximate?'Approximation using an available speaker.':'Automatic speaker matched by name.'} Changing identity resets the speaker.</p><div className="preview"><small>VOICE PREVIEW</small><p>{samples[prefs.tone]}</p><button disabled={muted} onClick={e=>{if(e.isTrusted&&canSpeak()){document.querySelectorAll(".voice-lab audio").forEach(a=>a.pause());playEnglish(samples[prefs.tone],prefs)}}}>▶ Play preview</button>{' '}
<button onClick={()=>{stopAudio()}}>Stop</button><p role="status">{previewStatus}</p></div>{saveError&&<p role="alert">{saveError}</p>}<button disabled={saving} className="primary full" onClick={save}>{saved?'Save and return':'Start with ATHENA'}</button><div className="future">Screen sharing · Semester 2<br/>Adaptive learning · Planned</div></aside>}</main><footer>ATHENA V0.2 · DEVELOPMENT BUILD</footer></>}
createRoot(document.getElementById('root')).render(<App/>);
