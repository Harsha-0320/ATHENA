import React,{useState,useLayoutEffect,useRef} from 'react'

const labels={untested:'Check first',review:'Review',practice:'Practise',strong:'Stronger recall'}

function KnowledgeGraph({steps,levels,chosen,select}){
 const root=useRef(null)
 const [paths,setPaths]=useState([])
 useLayoutEffect(()=>{
   const graph=root.current
   const draw=()=>{
     const rect=graph.getBoundingClientRect()
     const bounds=name=>graph.querySelectorAll('button')[steps.findIndex(s=>s.name===name)].getBoundingClientRect()
     setPaths(steps.flatMap(s=>s.requires.map(parent=>{
       const a=bounds(parent),b=bounds(s.name)
       const x=a.left+a.width/2-rect.left,y=a.bottom-rect.top
       const u=b.left+b.width/2-rect.left,v=b.top-rect.top-4
       const d=levels.get(s.name)-levels.get(parent)>1
         ? 'M'+x+' '+y+' v10 H6 V'+(v-10)+' H'+u+' V'+v
         : 'M'+x+' '+y+' C'+x+' '+(y+16)+' '+u+' '+(v-16)+' '+u+' '+v
       return {d,parent,child:s.name}
     })))
   }
   const observer=new ResizeObserver(draw)
   observer.observe(graph)
   graph.querySelectorAll('button').forEach(el=>observer.observe(el))
   draw()
   return ()=>observer.disconnect()
 },[steps,levels])
 return <div className="knowledge" ref={root}>
 <svg aria-hidden="true" width="100%" height="100%">
 <defs><marker id="prereq-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path fill="#D69F11" d="M0 0L8 4L0 8Z"/></marker></defs>
 {paths.map(({parent,child,d})=><path key={parent+child} d={d} fill="none" stroke={[parent,child].includes(chosen.name)?'#D69F11':'#9464ae'} strokeWidth="2" markerEnd="url(#prereq-arrow)"/>)}
 </svg>
 {[...new Set(levels.values())].sort((a,b)=>a-b).map(level=>
   <div className="road-level" key={level}>
   {steps.filter(s=>levels.get(s.name)===level).map(s=>
     <button key={s.name} type="button" aria-pressed={chosen.name===s.name} onClick={()=>select(s.name)}>
       <b>{s.name}</b><small>{s.state==='untested'?'Untested':labels[s.state]+' · '+Math.round(s.probability*100)+'%'}</small>
       {s.requires.length>0&&<small>After {s.requires.join(' + ')}</small>}
     </button>)}</div>)}
 </div>
}

export function Roadmap({plan,onTeach}){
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
 {mapped&&<><p className="muted tiny">Knowledge graph · Arrows lead from prerequisite to topic. Select a topic to explore it.</p>
 <KnowledgeGraph steps={steps} levels={levels} chosen={chosen} select={select}/></>}
 <div className="road-task" aria-live="polite"><strong>{chosen.name}</strong>
 <p>{chosen.task}</p>
 {mapped&&onTeach&&<button type="button" onClick={()=>onTeach(chosen.name)}>Teach me {chosen.name}</button>}
 {mapped&&!onTeach&&<small>Use General chat with an empty message to start a lesson.</small>}
 {chosen.state==='untested'&&<small>No recorded result for this topic. Check what you already know before studying it.</small>}
 {chosen.state==='review'&&<small>Recall is below 50%. Review the concept, then try it in another example.</small>}
 {chosen.state==='practice'&&<small>Try a different passage to build more evidence.</small>}
 {chosen.state==='strong'&&<small>Stronger recall across multiple passages. You can skip this review.</small>}
 </div>
 </section>
}
