import {Roadmap} from './Roadmap.jsx'
import React,{useState,useEffect} from 'react'
import {accountRequest} from './Account.jsx'

const groups=[['review','Review first'],['practice','Keep practising'],['strong','Stronger recall']]

export function Learner({api,user,revision,onTeach,onProfileChange}){
 const [open,setOpen]=useState(false)
 const [data,setData]=useState(null)
 const [goal,setGoal]=useState('')
 const [remember,setRemember]=useState(false)
 const [saving,setSaving]=useState(false)
 const [status,setStatus]=useState('')
 const [error,setError]=useState('')
 useEffect(()=>{
   if(!open||saving)return
   let cancelled=false
   accountRequest(api,'learner',{},user.token).then(result=>{
     if(cancelled)return
     setData(result)
     if(!data){setGoal(result.goal);setRemember(result.remember)}
   }).catch(e=>{if(!cancelled)setError(e.message)})
   return ()=>{cancelled=true}
 },[api,user.token,open,revision,saving])
 async function save(e){
   e.preventDefault()
   setError('')
   setSaving(true)
   try{
     const result=await accountRequest(api,'learner/settings',{goal,remember},user.token)
     setData(result)
     setGoal(result.goal)
     onProfileChange?.()
     setStatus('Learning profile saved.')
   }catch(err){setError(err.message)}
   finally{setSaving(false)}
 }
 return <section className="learner">
 <button aria-expanded={open} onClick={()=>{setOpen(!open);setError('')}}>{open?'Close learning profile':'My learning profile & graph'}</button>
 {open&&<div className="twin">
 <strong className="eyebrow">DIGITAL TWIN · {user.username}</strong>
 {error&&<p role="alert">{error}</p>}
 {!data&&!error&&<p>Loading progress…</p>}
 {data&&<>
 <form onSubmit={save} onChange={()=>setStatus('')}>
 <label>My learning goal
 <input type="text" value={goal} maxLength={180} disabled={saving} placeholder="What would you like to learn?" onChange={e=>setGoal(e.target.value)}/></label>
 <label><input type="checkbox" checked={remember} disabled={saving} onChange={e=>setRemember(e.target.checked)}/> Remember quiz terms in my local account</label>
 <p className="muted tiny">Saved terms guide local lessons and progress greetings. Turning this off and saving removes stored names. Numbered estimates remain.</p>
 <button type="submit" disabled={saving}>{saving?'Saving…':'Save profile'}</button> <span role="status">{status}</span>
 </form>
 {!!data.gaps?.length&&<section><h3>Knowledge gaps to check</h3>
 {data.gaps.slice(0,5).map((gap,i)=><p key={i}>{gap.name} · {gap.reason} · {Math.round(gap.probability*100)}% estimated recall</p>)}
 <small>Try a new example for the first concept. Repeating an identical passage does not change recall.</small></section>}
 <Roadmap key={JSON.stringify(data.roadmap)} plan={data.roadmap} onTeach={onTeach}/>
 {!data.total?<p>Upload a document and answer a quiz question to start tracking recall.</p>:<>
 <h3>{data.concepts.length} {data.concepts.length===1?'concept':'concepts'} · {data.total} counted {data.total===1?'answer':'answers'}</h3>
 <p className="muted">Review estimates below 50%. Stronger recall needs 80% or more across at least two passages. These estimates measure term recall.</p>
 {groups.map(([category,title])=>{
   const items=data.concepts.filter(c=>c.category===category)
   return items.length>0&&<div key={category}><h4>{title}</h4>
   {items.map((c,i)=><div className="estimate" key={i}>
   <span>{c.name} · {Math.round(c.probability*100)}%</span>
   <progress aria-label={c.name} value={c.probability} max="1"/>
   <small>{c.count===1?'First estimate':c.count+' passages'}</small></div>)}</div>
 })}
 {data.history.length>0&&<details><summary>Recent first attempts</summary>
 {data.history.map((e,i)=><p key={i}>{e.name} · {e.correct?'Correct':'Missed'} · {new Date(e.at).toLocaleString()}</p>)}
 </details>}
 </>}
 </>}
 </div>}
 </section>
}
