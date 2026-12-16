import React,{useRef,useState} from 'react'

export function StudyFile({api,auth,files,doc,select,onUploaded,setFiles,locked,pending,setPending}){
 const picker=useRef(null)
 const [error,setError]=useState('')
 async function update(batch,remove){
   setPending(true)
   setError('')
   let next=files
   const addedFiles=[]
   try{
     for(const file of batch){
       let kind=file?.name.split('.').pop().toLowerCase()
       let body=file
       if(file){
         if(next.length>=6)throw Error('Remove a file before adding another (six per session).')
         if(file.size>5242880)throw Error('Choose files up to 5 MB each.')
         if(['png','jpeg','jpg','webp'].includes(kind)){
           body=await (await import('./imageText.js')).imageText(file)
           kind='ocr'
         }else if(!['pdf','txt'].includes(kind)){
           throw Error('Choose a PDF, TXT, PNG, JPEG or WebP file.')
         }
       }
       const path=file?'upload?kind='+kind:remove.id+'/remove'
       const res=await fetch(api+'/api/study/'+path,{method:'POST',headers:{Authorization:auth},body})
       const data=await res.json()
       if(!res.ok&&!(res.status===404&&remove))throw Error(typeof data.detail==='string'?data.detail:'File unavailable.')
       if(file){
         const added={id:data.id,name:file.name,info:data.info}
         addedFiles.push(added)
         next=[...next,added]
         select(added)
       }else{
         next=next.filter(f=>f.id!==remove.id)
         if(doc?.id===remove.id)select(null)
       }
       setFiles(next)
     }
   }catch(e){setError(e.message)}
   finally{
     setPending(false)
     if(addedFiles.length)onUploaded(addedFiles)
   }
 }
 const disabled=pending||locked
 return <>
   {(files.length>0||pending||error)&&<div className="attachments">
     {files.length>0&&<button type="button" disabled={disabled} aria-pressed={!doc} onClick={()=>select(null)}>General chat</button>}
     {files.map(f=><span key={f.id}>
       <button type="button" disabled={disabled} aria-pressed={doc?.id===f.id} onClick={()=>select(f)}>{f.name}</button>
       <button type="button" disabled={disabled} aria-label={'Remove '+f.name} onClick={()=>update([null],f)}>×</button>
     </span>)}
     {pending&&<small role="status">Reading files locally…</small>}
     {error&&<small role="alert">{error}</small>}
   </div>}
   <input ref={picker} hidden multiple type="file" accept=".pdf,.txt,.jpg,.jpeg,.png,.webp" disabled={disabled} onChange={e=>{
     const batch=Array.from(e.target.files)
     e.target.value=''
     if(batch.length)update(batch)
   }}/>
   <button type="button" className="composer-icon" aria-label="Attach documents or images" title="PDF, TXT or English text in images · 5 MB each" disabled={disabled} onClick={()=>picker.current.click()}>
     <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg>
   </button>
 </>
}
