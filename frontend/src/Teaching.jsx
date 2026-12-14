import React,{useState} from 'react'

export function Groups(){
 const [operation,set]=useState('mean')
 const [score,change]=useState(90)
 const groups={A:[70,score],B:[80,60]}
 const values=Object.entries(groups).map(([name,items])=>{
   const total=items.reduce((sum,x)=>sum+x,0)
   return {name,items,value:operation==='mean'?total/items.length:total}
 })
 return <>
 <figcaption>Worked example · Pandas GroupBy</figcaption>
 <p>Group four marks by class, then combine each class into one result.</p>
 <div className="steps">{['mean','sum'].map(op=><button key={op} aria-pressed={operation===op} onClick={()=>set(op)}>{op==='mean'?'Average':'Total'}</button>)}</div>
 <p><code>df.groupby('class')['marks'].{operation}()</code></p>
 <label>Adjust the second mark in A · {score} <input type="range" min="0" max="100" value={score} onChange={e=>change(+e.target.value)}/></label>
 <div aria-live="polite">{values.map(({name,items,value})=><div key={name}>
 <p>{name} · ({items.join(' + ')}) {operation==='mean'?'÷ 2':''} = {value}</p>
 <div className="bar"><span>{name}</span><i style={{width:value/(operation==='mean'?1:2)+'%'}}/><b>{value}</b></div>
 </div>)}</div>
 </>
}

export function Plot({points}){
 const [index,select]=useState(0)
 const chosen=points[index]||points[0]
 const low=Math.min(0,...points.map(p=>p.value))
 const high=Math.max(0,...points.map(p=>p.value))
 const x=i=>35+285*i/(points.length-1)
 const y=v=>145-(v-low)*125/(high-low||1)
 return <>
 <figcaption>Function graph · {chosen.formula}</figcaption>
 <svg viewBox="0 0 346 170" role="img" aria-label={chosen.formula+' from x minus five to five'}>
 <path d={'M35 '+y(0)+' H320 M'+x(5)+' 12 V150'} stroke="#bdaac5"/>
 <polyline fill="none" stroke="#D69F11" strokeWidth="2.6" points={points.map((p,i)=>x(i)+','+y(p.value)).join(' ')}/>
 <circle cx={x(index)} cy={y(chosen.value)} r="5" fill="white"/>
 <g fill="white" fontSize="10"><text x="2" y="20">{high}</text><text x="2" y="145">{low}</text><text x="30" y="162">−5</text><text x="175" y="162">0</text><text x="315" y="162">5</text></g>
 </svg>
 <label>Explore x <input type="range" min="0" max="10" value={index} onChange={e=>select(+e.target.value)}/></label>
 <p aria-live="polite">x = {chosen.x} · y = {chosen.value}</p>
 </>
}

export function Process({steps}){
 const [index,select]=useState(0)
 return <>
 <figcaption>Process diagram · Select a stage</figcaption>
 <div className="flow-path">{steps.map((step,i)=><React.Fragment key={i}>
 {i>0&&<span aria-hidden="true">→</span>}
 <button aria-pressed={i===index} onClick={()=>select(i)}>{step}</button></React.Fragment>)}</div>
 <p aria-live="polite">{index+1} of {steps.length} · {steps[index]}{index+1<steps.length?' leads to '+steps[index+1]: ' completes the sequence.'}</p>
 </>
}
