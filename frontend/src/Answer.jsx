import React,{useState} from 'react'
import {visualFor} from './visuals.js'

const jdbc=[
 ['Java application','A repository asks for a student using a SQL query and a student ID.'],
 ['JdbcTemplate','Spring binds the ID to a query parameter and manages JDBC resources.'],
 ['JDBC driver','The driver sends the query over a database connection.'],
 ['Database','The database runs the query and returns matching rows.'],
 ['RowMapper','For each row, Spring calls your mapper to create a Java object.']
]

function Journey(){
 const [index,select]=useState(0)
 return <>
   <figcaption>Spring JDBC · Reading a student record</figcaption>
   <div className="steps">{jdbc.map(([label],i)=>
     <button key={label} aria-pressed={index===i} onClick={()=>select(i)}>{i+1} · {label}</button>
   )}</div>
   <p aria-live="polite">{jdbc[index][1]}</p>
   <button onClick={()=>select((index+1)%jdbc.length)}>{index===4?'Start again':'Next step →'}</button>
 </>
}

function Structure({stack}){
 const [items,set]=useState(['A','B','C'])
 const [next,advance]=useState(3)
 const out=stack?items.length-1:0
 return <>
   <figcaption>{stack?'Stack · Last in, first out':'Queue · First in, first out'}</figcaption>
   <div className="steps">{items.map((item,i)=><span key={item} className={i===out?'out':''}>{item}</span>)}</div>
   <p aria-live="polite">{items.length?items[out]+' comes out next. New items enter on the right.':'Empty'}</p>
   <button disabled={items.length>=7} onClick={()=>{set([...items,next<26?String.fromCharCode(65+next):String(next+1)]);advance(next+1)}}>{stack?'Push':'Enqueue'}</button>{' '}
   <button disabled={!items.length} onClick={()=>set(items.filter((_,i)=>i!==out))}>{stack?'Pop':'Dequeue'}</button>
 </>
}

function Growth(){
 const [n,set]=useState(6)
 const curve=f=>Array.from({length:n+1},(_,x)=>(12+30*x)+','+(154-1.4*f(x))).join(' ')
 return <>
  <figcaption>Example growth · Input size vs operations</figcaption>
  <svg viewBox="0 0 330 178" role="img" aria-label="Linear and quadratic operation counts for input sizes zero to ten">
   <path d="M12 14V154H312" stroke="#998ba0" fill="none"/>
   {[x=>x,x=>x*x].map((f,i)=><polyline key={i} fill="none" stroke={i?'#D69F11':'#cd8cff'} strokeWidth="3" points={curve(f)}/>)}
   <g fill="white" fontSize="10"><text x="1" y="10">100</text><text x="10" y="170">0</text><text x="302" y="170">10</text></g>
  </svg>
  <label>Input size {n} <input type="range" min="1" max="10" value={n} onChange={e=>set(Number(e.target.value))}/></label>
  <p><strong>Linear n = {n}</strong> · <b>Quadratic n² = {n*n}</b></p>
 </>
}

function Lesson({view}){

 if(!view)return null
 const {type,points,steps}=view
 return <figure className="lesson">
  {type==='jdbc'&&<Journey/>}
  {type==='growth'&&<Growth/>}
  {(type==='stack'||type==='queue')&&<Structure stack={type==='stack'}/>}
  {steps&&<><figcaption>Process flow</figcaption><ol>{steps.map((step,i)=><li key={i}>{step}</li>)}</ol></>}
  {points&&<><figcaption>{view.title}</figcaption>{points.map(p=><div className="bar" key={p.label}>
    <span>{p.label}</span><i style={{width:100*p.value/Math.max(...points.map(v=>v.value))+'%'}}/><b>{p.value}{p.unit}</b>
  </div>)}</>}
 </figure>
}

export function Answer({question,reply,complete}){
 const initial=visualFor(question,'')
 return <>
  <Lesson view={initial}/>
  {reply.split('\n').map((line,i)=>{
   const Tag=/^#{1,6} /.test(line)?'h3':'p'
   return line.trim() && <Tag key={i}>{line.replace(/^#{1,6} /,'').split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((s,j)=>
     j%2 ? (s.startsWith('*')?<strong key={j}>{s.slice(2,-2)}</strong>:<code key={j}>{s.slice(1,-1)}</code>) : s
   )}</Tag>
  })}
  {complete&&!initial&&<Lesson view={visualFor(question,reply)}/>}

 </>
}
