import React,{useState} from 'react'

const labels={untested:'Check first',review:'Review',practice:'Practise',strong:'Stronger recall'}

export function Roadmap({plan}){
 const [selection,select]=useState(null)
 if(!plan)return <p className="muted">Set a goal such as “Learn GroupBy” or “Use JdbcTemplate” to see a learning path. The current map covers Pandas, SQL and Java/Spring Boot.</p>
 const {steps,target,reason,mapped}=plan
 const next=steps.find(s=>s.state!=='strong')
 const chosen=steps.find(s=>s.name===selection)||next||steps.at(-1)
 const levels=new Map()
 for(const step of steps)levels.set(step.name,1+Math.max(0,...step.requires.map(n=>levels.get(n))))
 return <section className="roadmap" aria-label="Learning roadmap">
 <div className="eyebrow">{mapped?'LEARNING ROADMAP':'REVIEW SUGGESTION'}</div>
 <h3>{target}</h3><p>{reason}</p>
 {!mapped&&<p>No prerequisite links are available for this term. Use its quiz feedback to guide your review.</p>}
 <p className="next">{next?'Next · '+next.name:'Stronger recall across this path. Try the final task independently.'}</p>
 {mapped&&<><p className="muted tiny">Select a topic to see its task. Topics on the same row can be studied independently.</p>
 {[...new Set(levels.values())].sort((a,b)=>a-b).map(level=>
 <div className="road-level" key={level}>
 {steps.filter(s=>levels.get(s.name)===level).map(s=>
 <button key={s.name} type="button" aria-pressed={chosen.name===s.name} onClick={()=>select(s.name)}>
 <b>{steps.indexOf(s)+1} · {s.name}</b>
 <small>{labels[s.state]}{s.probability===null?' · Untested':' · '+Math.round(s.probability*100)+'%'}</small>
 {s.requires.length>0&&<small>After {s.requires.join(' + ')}</small>}
 </button>)}</div>)}</>}
 <div className="road-task" aria-live="polite"><strong>{chosen.name}</strong>
 <p>{chosen.task}</p>
 {chosen.state==='untested'&&<small>No recorded result for this topic. Check what you already know before studying it.</small>}
 {chosen.state==='review'&&<small>Recall is below 50%. Review the concept, then try it in another example.</small>}
 {chosen.state==='practice'&&<small>Try a different passage to build more evidence.</small>}
 {chosen.state==='strong'&&<small>Stronger recall across multiple passages. You can skip this review.</small>}
 </div>
 </section>
}
