import {Practice} from './Practice.jsx'
import React,{useState} from 'react'

export function StudyFile({api,user,doc,change,locked,pending,setPending,stopAudio,onProgress}){

 const [error,setError]=useState('')
 async function update(file){
   setPending(true)
   setError('')
   try{
     const kind=file?.name.split('.').pop().toLowerCase()
     if(file&&(!['pdf','txt'].includes(kind)||file.size>5242880))throw Error('Choose a PDF or TXT up to 5 MB.')
     const path=file?'upload?kind='+kind:doc.id+'/remove'
     const res=await fetch(api+'/api/study/'+path,{method:'POST',headers:{Authorization:'Bearer '+user.token},body:file})
     const data=await res.json()
     if(!res.ok&&!(res.status===404&&!file))throw Error(typeof data.detail==='string'?data.detail:'Document unavailable.')
     change(file?{id:data.id,name:file.name}:null)
   }catch(e){setError(e.message)}
   finally{setPending(false)}
 }
 if(!user)return <p className="muted center">Sign in through Settings to study a PDF or TXT.</p>
 return <div className="center">
 {doc?<><span style={{overflowWrap:'anywhere'}}>Studying {doc.name} · Local only </span>
 <button disabled={pending||locked} onClick={()=>update(null)}>Remove and clear chat</button> <Practice onProgress={onProgress} key={doc.id} api={api} user={user} doc={doc} locked={pending||locked} stopAudio={stopAudio}/></>:
 <label>Study a PDF or TXT · 5 MB max · Upload clears chat
 <input type="file" accept=".pdf,.txt" disabled={pending||locked} onChange={e=>{
   const file=e.target.files[0]
   e.target.value=''
   if(file)update(file)
 }}/></label>}
 {pending&&<p role="status">Updating document…</p>}
 {error&&<p role="alert">{error}</p>}
 </div>
}
