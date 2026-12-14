import React from 'react'

const dial=Array.from({length:120},(_,i)=>
  <path key={i} transform={'rotate('+i*3+')'} d={'M0 -170v'+(i%5?5:12)}
    stroke={i%5?'#be8ed7':'#f1c660'} strokeWidth={i%5?1:2} opacity={i%5?.5:1}/>)

export function AthenaCore({state,onMic,disabled}){
 const Tag=onMic?'button':'div'
 return <Tag className={'athena-core '+state} onClick={onMic} disabled={disabled}
   aria-label={onMic?(state==='listening'?'Finish recording':'Ask ATHENA by voice'):undefined}>
   <svg viewBox="-200 -200 400 400" aria-hidden="true">
     <defs>
       <radialGradient id="heart">
         <stop stopColor="#12071a"/><stop offset=".7" stopColor="#09050c"/>
         <stop offset=".94" stopColor="#31064b"/><stop offset="1" stopColor="#54077B"/>
       </radialGradient>
       <linearGradient id="alloy" x2="1" y2="1">
         <stop stopColor="#54077B"/><stop offset=".28" stopColor="#da9bff"/>
         <stop offset=".51" stopColor="#54077B"/><stop offset=".84" stopColor="#b765ec"/><stop offset="1" stopColor="#54077B"/>
       </linearGradient>
     </defs>
     <g fill="none" stroke="url(#alloy)">
       <circle r="184" opacity=".55"/><circle r="178" strokeWidth="3" strokeDasharray="116 7 10 7"/>
       {dial}
       <g className="rotor">
         <circle r="150" strokeWidth="6" strokeDasharray="99 9 36 13"/>
         <circle r="143" stroke="#D69F11" strokeWidth="2" strokeDasharray="40 184"/>
         <circle r="133" strokeWidth="6" strokeDasharray="2 5" opacity=".8"/>
       </g>
       <circle r="123" strokeWidth="2"/>
       <circle className="pulse" r="114" fill="url(#heart)" strokeWidth="4"/>
       <circle r="108" stroke="#D69F11" opacity=".65"/>
       {[0,90,180,270].map(a=><g key={a} transform={'rotate('+a+')'}>
         <path d="M-16 -182H16" stroke="#D69F11" strokeWidth="3"/>
         <circle cy="-182" r="3" fill="#fff3bc" stroke="none"/>
       </g>)}
     </g>
     <text fill="white" textAnchor="middle" x="2" y="6" fontSize="29" fontWeight="600" letterSpacing="4">ATHENA</text>
     <g fill="#D69F11">{[4,8,14,7,18,11,6,12,4].map((h,i)=>
       <rect className="wave" key={i} x={i*6-25} y={36-h/2} width="2" height={h} rx="1" style={{animationDelay:-i*.13+'s'}}/>)}</g>
   </svg>
 </Tag>
}
