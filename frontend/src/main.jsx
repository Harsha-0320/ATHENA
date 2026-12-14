import {AthenaCore} from './AthenaCore.jsx'
import {Learner} from './Learner.jsx'
import {Practice} from './Practice.jsx'
import {StudyFile} from './StudyFile.jsx'
import {offlinePlayer,localVoice} from './offlinePlayer.js'
import {Account,accountRequest} from './Account.jsx'

import {Answer} from './Answer.jsx'
import {record} from './microphone.js'
import {readReply,narration} from './reply.js'
import {chooseVoice,createPreview} from './preview.js';
import React,{useState,useEffect,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
const API=location.hostname==='localhost'?'http://localhost:8000':'http://127.0.0.1:8000';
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
 const [cloudHelp,setCloudHelp]=useState(false)
 const [allowOnline,setAllowOnline]=useState(false)
 const [voices,setVoices]=useState([]),[online,setOnline]=useState(false),[input,setInput]=useState(''),[messages,setMessages]=useState([]),[busy,setBusy]=useState(false),[listening,setListening]=useState(false),[speaking,setSpeaking]=useState(false),[notice,setNotice]=useState(''),[settings,setSettings]=useState(!saved);
 const activeAudio=useRef(null); const recognition=useRef(null); const end=useRef(null);
 useEffect(()=>{let active=true;const check=()=>fetch(API+'/api/health').then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{if(active){setOnline(true);setMode(data.mode || 'diagnostic')}}).catch(()=>active&&setOnline(false));check();const timer=setInterval(check,5000);return()=>{active=false;clearInterval(timer)}},[]);
 useEffect(()=>{if(!window.speechSynthesis)return;const load=()=>setVoices(window.speechSynthesis.getVoices());load();window.speechSynthesis.addEventListener('voiceschanged',load);return()=>{window.speechSynthesis.removeEventListener('voiceschanged',load);preview.stop()}},[]);
 const [restoring,setRestoring]=useState(true)
 const [away,setAway]=useState(false)
 useEffect(()=>{
   if(settings||restoring||!end.current)return
   const observer=new IntersectionObserver(([entry])=>setAway(entry.boundingClientRect.top>window.innerHeight))
   observer.observe(end.current)
   return ()=>observer.disconnect()
 },[settings,restoring])
 function update(key,value){
   stopAudio()
   setPrefs(p=>({...p,[key]:value,...(key==='identity'?{voice:''}:{})}))
 }
 const [user,setUser]=useState(null)
 const [files,setFiles]=useState([])
 const [guest,setGuest]=useState(()=>crypto.randomUUID().replaceAll('-',''))
 const auth=user?'Bearer '+user.token:'Guest '+guest
 function selectFile(next){
   stopAudio()
   setCloudHelp(false)
   setAllowOnline(false)
   setDoc(next)
   setNotice('')
   if(next&&!muted&&localVoice(saved))fetch(API+'/api/speech/prepare',{method:'POST'}).catch(()=>{})
 }
 const [memory,setMemory]=useState('')
 const [saving,setSaving]=useState(false)
 const [saveError,setSaveError]=useState('')
 const pendingWelcome=useRef(false)
 const [retry,setRetry]=useState(0)
 const [restoreError,setRestoreError]=useState(false)
 useEffect(()=>{
   let live=true
   accountRequest(API,'session',{}).then(data=>{
     if(!live)return
     if(data)changeAccount(data,false)
     setRestoring(false)
   }).catch(()=>{
     if(live){setRestoreError(true);setRestoring(false)}
   })
   return ()=>{live=false}
 },[retry])
 function changeAccount(next,welcome=true){
   pendingWelcome.current=Boolean(next&&welcome)
   stopAudio()
   setCloudHelp(false)
   setAllowOnline(false)
   setDoc(null)
   setFiles([])
   setGuest(crypto.randomUUID().replaceAll('-',''))
   setRestoreError(false)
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
   setCloudHelp(!doc&&allowOnline)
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
 function canSpeak(){
   return !muted && !document.hidden && !navigator.webdriver &&
     (navigator.userActivation?.isActive ?? true)
 }
 useEffect(()=>{
   const key=e=>{
     if(e.key!=='Escape')return
     const mic=recognition.current
     if(mic){mic.cancelled=true;mic.stop?.()}
     stopAudio()
   }
   const sync=e=>{
     if(e.key!=='athena-muted')return
     if(e.newValue==='true')stopAudio()
     setMuted(e.newValue==='true')
   }
   window.addEventListener('pagehide',stopAudio)
   window.addEventListener('keydown',key)
   window.addEventListener('storage',sync)
   return ()=>{
     window.removeEventListener('pagehide',stopAudio)
     window.removeEventListener('keydown',key)
     window.removeEventListener('storage',sync)
     stopAudio()
   }
 },[preview])
 function localPlayer(lang,id){
   return offlinePlayer(API,lang,(active,message)=>{
     setSpeaking(active)
     setPreviewStatus(message)
   },id)
 }
 function playEnglish(text,choice){
   stopAudio()
   const id=localVoice(choice)
   if(!id)return preview.play(text,choice)
   try{
     const player=localPlayer('en',id)
     activeAudio.current=player
     player.play(text,choice)
   }catch{setPreviewStatus('Local voice unavailable in this browser.')}
 }
 useEffect(()=>{
   if(!settings&&!muted&&localVoice(saved))fetch(API+'/api/speech/prepare',{method:'POST'}).catch(()=>{})
 },[saved,settings,muted])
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
 function prepareNarration(){
   if(!canSpeak())return null
   try{
     const id=localVoice(saved)
     return narration(id?localPlayer(language,id):preview,saved)
   }catch{setNotice('Audio unavailable in this browser.');return null}
 }
 async function send(text=input,resume=false,voiceSession=null){
   const prior=doc?messages.filter(m=>m.fileId===doc.id&&m.sources?.length):[]
   const excerpts=prior.flatMap(m=>m.sources)
   const studyRequest=doc&&{
     message:text,stream:true,general:true,
     previous:prior.at(-1)?.topicRequest||'',
     last_pages:prior.at(-1)?.sources.map(s=>s.page).slice(0,8)||[],
     covered:[...new Set(excerpts.map(s=>s.section).filter(Boolean))].slice(-100),
     pages:[...new Set(excerpts.map(s=>s.page))]
   }
   const prefix=resume?messages.at(-1).text:''
   text=text.trim()
   if(!text||(!voiceSession&&(busy||listening))||uploading||settings)return
   if(!voiceSession)stopAudio()
   setBusy(true)
   setNotice('')
   const audio=voiceSession?voiceSession.audio:prepareNarration()
   activeAudio.current=audio
   if(!resume)setInput('')
   if(!resume)setMessages(list=>[...list,{role:'You',text},{role:'ATHENA',text:'Thinking…'}])
   const show=(reply,role='ATHENA',limited=false,source='Local',sources=[],city=false)=>setMessages(m=>[...m.slice(0,-1),{role,text:prefix+reply,limited,source,sources,city,file:doc?.name,fileId:doc?.id,topicRequest:studyRequest?.previous&&/\b(other|remaining|next|more|it|those|them|that)\b/i.test(text)?studyRequest.previous:text}])
   const controller=new AbortController()
   request.current=controller
   const timeout=setTimeout(()=>controller.abort(),300000)
   let complete=false
   try{
     const r=await fetch(API+(doc?'/api/study/'+doc.id+'/ask':'/api/chat'),{
       method:'POST',headers:{'Content-Type':'application/json',...(doc?{Authorization:auth}:{})},
       body:JSON.stringify(doc?studyRequest:{message:text,language,provider:cloudHelp&&!resume?'auto':'local',preferences:saved,history:resume?history.slice(0,-1):history,continuation:prefix.slice(-12000),stream:true,learning_note:user?.memory||''}),
       signal:controller.signal
     })
     const fallback=r.headers.get('X-Athena-Fallback')==='local'
     if(fallback&&request.current===controller)setNotice('Cloud unavailable. Answering locally.')
     const data=await readReply(r,reply=>{
       if(request.current!==controller)return
       show(reply,'ATHENA',false,doc?'Local · checking sources':'Local')
       audio?.push(reply)
     })
     if(request.current!==controller)return
     if(!r.ok||!data.reply){
       setNotice(typeof data.detail==='string'?data.detail:'Check preferences and message length.')
       return
     }
     if(doc&&data.source==='General knowledge · local')setNotice('No matching file excerpt. Answered from general knowledge.')
     if(data.repeated)setNotice('Stopped a repeated list item. The distinct items are shown above.')
     if(data.fallback)setNotice('Cloud unavailable. Answering locally.')
     const weather=data.mode==='weather'
     const ai=data.mode==='ai'
     const clock=data.mode==='clock'
     if(doc&&data.limited)setNotice("Answer reached the model limit. Ask about the remaining points separately.")
     show(data.reply,weather?'ATHENA · Weather':ai?'ATHENA':data.mode==='retrieval'?'ATHENA · document search':clock?'ATHENA · local clock':'ATHENA · diagnostic',!doc&&data.limited,ai?data.source:null,data.sources,data.needs_city)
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
 const [micOff,setMicOff]=useState(false)
 async function mic(){
   if(listening){recognition.current?.stop?.();return}
   interrupt()
   const session={}
   recognition.current=session
   if(!input.trim()){
     session.audio=prepareNarration()
     activeAudio.current=session.audio
   }
   setMicOff(false)
   setListening(true)
   setNotice('Opening microphone…')
   try{
     const text=await record(API,session,message=>{
       if(session.cancelled){session.stop?.();return}
       setMicReady(Boolean(session.stop))
       setMicOff(!session.stop)
       setNotice(message)
     },language)
     if(session.cancelled){setNotice('Voice command cancelled.');return}
     if(!input.trim()&&!document.hidden&&text.trim()&&(!session.audio||activeAudio.current===session.audio)){
       send(text,false,session)
     }else{
       session.audio?.stop()
       setInput(old=>[old.trim(),text].filter(Boolean).join(' '))
       setNotice('Transcript ready. Review and press Send.')
     }
   }catch(error){
     session.audio?.stop()
     if(session.cancelled){setNotice('Voice command cancelled.');return}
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
 if(restoring)return <main className="center">Opening ATHENA…</main>
 return <>{restoreError&&!user&&<p role="alert" className="center">Could not check your saved sign-in. <button onClick={()=>{setRestoring(true);setRestoreError(false);setRetry(n=>n+1)}}>Retry sign-in</button></p>}<header><div className="brand">A T H E N A </div>{user&&<strong className="account-name">{user.username}</strong>}<button aria-pressed={muted} onClick={toggleMute}>{muted?"Unmute ATHENA":"Mute ATHENA"}</button><div className="status"><span className={online?'dot on':'dot'}/>{online?'Backend online':'Backend offline'}</div>{saved&&<button disabled={uploading||busy||listening||saving} onClick={()=>{
   stopAudio()
   setMemory(user?.memory||'')
   setPrefs(saved)
   setAllowOnline(cloudHelp)
   setSettings(!settings)
 }}>{settings?'Cancel':'Settings'}</button>}</header><main className={settings?'layout':'layout solo'}><section className="workspace"><div className="assistant-panel"><div className="eyebrow">ADAPTIVE INTELLIGENCE / ENGLISH</div><AthenaCore state={listening?(micReady?'listening':'thinking'):speaking?'speaking':busy?'thinking':'idle'} onMic={settings?undefined:mic} disabled={uploading||(listening&&!micReady)}/><h1>{settings?'Choose your ATHENA':user?'Welcome, '+user.username:'How may I assist you?'}</h1>
 {settings?<p className="muted center">Select a voice, tone and pace. Preview your choice before starting.</p>:<>
 <p className="center">{saved.identity} · {saved.pace} · {saved.tone}</p><p className="muted center">{listening?(micReady?'Listening':micOff?'Mic off · Transcribing':'Opening mic'):speaking?'Speaking':busy?'Responding':'Awaiting your command'} · {!online?'Backend offline':mode==='ai'?(cloudHelp?'Cloud help enabled':'Local AI ready'):mode==='diagnostic'?'Diagnostic mode':'Model unavailable'}</p>
 {user&&<Learner key={user.username} api={API} user={user} revision={revision}/>}
 {doc&&<div className="selected-file">Studying {doc.name} · Local only
 {user&&<Practice onProgress={()=>setRevision(v=>v+1)} key={doc.id} api={API} user={user} doc={doc} locked={uploading||busy||listening||settings} stopAudio={stopAudio}/>}</div>}
 </>}</div>
 {!settings&&<div className="chat-panel">
 <div className="conversation" aria-live="polite">{messages.length===0&&<p className="muted">{doc?'Ask about your document. Follow up on this file or select another.':mode==='ai'?'Ask a question. ATHENA uses up to six recent exchanges for context.':'Check the backend status before starting a conversation.'}</p>}{messages.map((m,i)=><article key={i} className={m.role==='You'?'message user':'message'}><small>{m.role}{m.file&&" · "+m.file}{m.source&&' · '+m.source}</small><>{m.role==="ATHENA"?<Answer question={messages[i-1]?.text||""} reply={m.text} complete={!busy||i<messages.length-1}/>:<p>{m.text}</p>}</>{m.role==='ATHENA · Weather'&&<><a style={{color:'#D69F11'}} href="https://open-meteo.com/" rel="noreferrer" target="_blank">Weather data by Open-Meteo</a>
 {m.city&&i===messages.length-1&&<form className="composer" onSubmit={e=>{
   e.preventDefault()
   const city=e.currentTarget.elements.city.value.trim()
   if(city)send((/tomorrow/i.test(messages[i-1]?.text)?'Weather tomorrow in ':'Weather in ')+city)
 }}><input name="city" aria-label="City for Open-Meteo" placeholder="City for Open-Meteo" maxLength={48} required/><button disabled={busy||listening||uploading}>Check weather</button></form>}</>}
 {m.sources?.map((s,j)=><details key={j}><summary>Source · Page {s.page} · {s.topic?s.relation+' · '+s.topic:'Excerpt '+(j+1)}</summary><p>{s.text}</p></details>)}{m.limited&&!doc&&i===messages.length-1&&!busy&&<button className="primary" disabled={listening} onClick={()=>send(messages[i-1].text,true)}>Continue answer</button>}</article>)}<div ref={end} style={{height:1}}/></div>{away&&messages.length>0&&<button className="latest" onClick={()=>end.current?.scrollIntoView({block:"center"})}>Jump to latest ↓</button>}{messages.length>0&&<button disabled={uploading||busy||listening||saving} onClick={()=>{stopAudio();setCloudHelp(false);setHistory([]);setMessages([]);setInput('');setNotice('')}}>Clear conversation</button>}<form onSubmit={e=>{e.preventDefault();send()}} className="composer">
 <StudyFile api={API} auth={auth} files={files} setFiles={setFiles} doc={doc} select={selectFile} locked={busy||listening||settings} pending={uploading} setPending={setUploading}/>
 <button type="button" className="composer-icon" aria-pressed={listening} disabled={uploading||(listening&&!micReady)} onClick={mic} title="Voice commands send after 3 seconds of silence. Escape cancels." aria-label="Toggle microphone"><svg viewBox="0 0 24 24" aria-hidden="true">{listening?<rect x="5" y="5" width="14" height="14" rx="3" fill="currentColor"/>:<><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M9 22h6"/></>}</svg></button><input disabled={busy||listening} aria-label="Message" value={input} onChange={e=>setInput(e.target.value)} placeholder="Enter a command…"/>{busy?<button type="button" className="primary" onClick={interrupt}>Stop reply</button>:<button className="primary" disabled={uploading||listening||!input.trim()}>Send</button>}</form><p role="status" className="muted">{notice}</p><p role="status">{previewStatus}</p>{(previewStatus||(busy&&!muted))&&<button onClick={stopAudio}>Stop audio</button>}</div>}</section>{settings&&<aside><div className="eyebrow">PERSONALITY ENGINE</div><Account api={API} user={user} change={changeAccount} memory={memory} setMemory={setMemory} locked={saving}/>{!doc&&<div className="cloud-help">
 <button type="button" disabled={saving} aria-pressed={allowOnline} onClick={()=>setAllowOnline(v=>!v)}>{allowOnline?'Use local only':'Enable ChatGPT'}</button>
 <p className="muted tiny">{allowOnline?'Cloud selected':'Local only'} · ChatGPT receives selected messages and tone after saving. Files stay local. Weather sends the city to Open-Meteo.</p>
 </div>}<h2>Voice settings</h2>
<p className="muted">Choose your preferred communication style.</p>{[['identity','Voice identity',['Male','Female','Neutral']],['tone','Tone',['Friendly','Professional','Strict','Sarcastic']],['pace','Voice pace',['Slow','Medium','Fast']]].map(([key,label,opts])=><fieldset key={key}><legend>{label}</legend><div className="choices">{opts.map(o=><button key={o} aria-pressed={prefs[key]===o} className={prefs[key]===o?'selected':''} onClick={()=>update(key,o)}>{o}</button>)}</div></fieldset>)}<label htmlFor="voice">English voice</label><select id="voice" value={prefs.voice} onChange={e=>update('voice',e.target.value)}>{prefs.identity!=='Neutral'&&<option value={prefs.identity==='Male'?'athena:am_michael':'athena:af_heart'}>ATHENA · Natural {prefs.identity}</option>}<option value="">Automatic — {chooseVoice(voices,{...prefs,voice:''}).voice?.name || 'browser default'}</option>{voices.filter(v=>/^en\b/i.test(v.lang)).map(v=><option key={v.voiceURI} value={v.voiceURI}>{v.name} ({v.lang})</option>)}</select><p className="muted tiny">{prefs.voice?'Manual speaker overrides automatic selection.':speaker.approximate?'Approximation using an available speaker.':'Automatic speaker matched by name.'} Changing identity resets the speaker.</p><div className="preview"><small>VOICE PREVIEW</small><p>{samples[prefs.tone]}</p><button disabled={muted} onClick={e=>{if(e.isTrusted&&canSpeak()){playEnglish(samples[prefs.tone],prefs)}}}>▶ Play preview</button>{' '}
<button onClick={()=>{stopAudio()}}>Stop</button><p role="status">{previewStatus}</p></div>{saveError&&<p role="alert">{saveError}</p>}<button disabled={saving} className="primary full" onClick={save}>{saved?'Save and return':'Start with ATHENA'}</button><div className="future">Screen sharing · Semester 2</div></aside>}</main><footer>ATHENA V0.7</footer></>}
createRoot(document.getElementById('root')).render(<App/>);
