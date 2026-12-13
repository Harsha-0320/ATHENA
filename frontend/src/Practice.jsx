import React,{useState} from 'react'

function RecallEstimate({progress}){
 if(!progress)return null
 const percent=p=>Math.round(p*100)+'%'
 return <div className="estimate">
   <span>Estimated recall · {progress.counted&&percent(progress.before)+' → '}{percent(progress.probability)}</span>
   <progress aria-label="Estimated recall" value={progress.probability} max="1"/>
   <small>{progress.number&&<>Concept {progress.number} · </>}{progress.count} distinct {progress.count===1?'passage':'passages'}{progress.count===1?' · Early estimate':''}
   {!progress.counted&&' · Already counted. Practice only.'}</small>
 </div>
}


export function Practice({api,user,doc,locked,stopAudio,onProgress}){
 const [round,setRound]=useState(null)
 const [answer,setAnswer]=useState('')
 const [pending,setPending]=useState(false)
 const [error,setError]=useState('')
 const disabled=locked||pending
 const card=round?.items[round.results.length]
 const missed=round?.items.filter((_,i)=>round.results[i]?.correct===false)||[]
 async function request(action,body){
   setPending(true)
   setError('')
   stopAudio()
   try{
     const response=await fetch(api+'/api/study/'+doc.id+'/'+action,{
       method:'POST',headers:{Authorization:'Bearer '+user.token,'Content-Type':'application/json'},
       body:JSON.stringify(body)
     })
     const data=await response.json()
     if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:'Please check your answer.')
     if(action==='practice')start(data.questions.map((q,index)=>({...q,index})))
     else {setRound({...round,feedback:data});onProgress?.()}
   }catch(e){setError(e.message)}
   finally{setPending(false)}
 }
 function start(items){
   setAnswer('')
   setRound({items,results:[],feedback:null})
 }
 function advance(){
   setAnswer('')
   setRound({...round,results:[...round.results,round.feedback],feedback:null})
 }
 return <>
 {!round?<button disabled={disabled} onClick={()=>request('practice')}>{pending?'Preparing concept questions…':'Quiz me'}</button>:
 <section className="practice" aria-label="Concept quiz">
 <button className="exit" disabled={pending} onClick={()=>{setRound(null);setError('')}}>End quiz</button>
 {card?<><strong>Question · {round.results.length+1} of {round.items.length} · Page {card.page}</strong>
 <p>{card.prompt}</p>
 {round.feedback?<div aria-live="polite">
 <strong>{round.feedback.correct?'Correct':'Review this term'} · {round.feedback.answer}</strong>
 <RecallEstimate progress={round.feedback.progress}/>
 <p>Page {round.feedback.page} · {round.feedback.excerpt}</p>
 <button className="primary" disabled={disabled} onClick={advance}>{round.results.length+1===round.items.length?'See score':'Next question'}</button>
 </div>:<form onSubmit={e=>{e.preventDefault();if(!disabled&&answer.trim())request('check',{index:card.index,answer})}}>
 <p className="muted tiny">Your first answer per concept and passage updates your saved recall estimate.</p>
 <label>Name the concept, method or short term from your document.
 <input autoComplete="off" maxLength={120} value={answer} disabled={disabled} onChange={e=>setAnswer(e.target.value)}/></label>
 <button className="primary" disabled={disabled||!answer.trim()}>Check answer</button>
 </form>}</>:<>
 <strong>Round score · {round.items.length-missed.length} / {round.items.length}</strong>
 <details><summary>Recall estimates · lowest first</summary>
 <p>These are approximate predictions from quiz answers. The starting estimate is 30%.</p>
 {round.results.filter(r=>r.progress).sort((a,b)=>a.progress.probability-b.progress.probability).map(r=>
 <div key={r.answer}><strong>{r.answer} · Page {r.page}</strong><RecallEstimate progress={r.progress}/></div>)}
 </details>
 {missed.length?<><p>Review {round.results.filter(r=>!r.correct).map(r=>r.answer+' (page '+r.page+')').join(', ')}</p>
 <button className="primary" disabled={disabled} onClick={()=>start(missed)}>Retry missed questions</button></>:<p>You answered every question in this round correctly.</p>}
 </>}
 </section>}
 {error&&<p role="alert">{error}</p>}
 </>
}
