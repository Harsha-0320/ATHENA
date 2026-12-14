// Accept only complete, bounded series with a shared unit. Never evaluate model output.
export function series(text) {
  const rows = text.trim().replace(/^(?:plot|graph|chart|compare|draw a bar chart for)\s*:?\s*/i,'')
    .split(/[,;\n]/).map(s=>s.trim()).filter(Boolean)
  if(rows.length < 2 || rows.length > 10) return
  const points = []
  for(const row of rows){
    const match = row.match(/^([\p{L}][\p{L}\d _-]{0,26}?)\s*(?:[:=]\s*|\s+)(\d{1,9}(?:\.\d{1,4})?)\s*(%|ms|s|kg|km|MB|GB)?\.?$/u)
    if(!match) return
    const [,label,value,unit=''] = match
    if(points.some(p=>p.unit!==unit || p.label===label)) return
    points.push({label,value:Number(value),unit})
  }
  if(points.some(p=>p.value>0)) return points
}

export function visualFor(question, reply) {
  if(/\b(?:no visuals?|text only|without (?:a )?(?:graph|diagram|chart))\b/i.test(question)) return
  const plot=functionPlot(question)
  if(plot)return {type:'function',plot}
  const points=series(question.replace(/^(?:please )?(?:show|draw|make|plot) (?:me )?(?:a )?(?:bar )?(?:graph|chart) (?:of|for) /i,''))
  if(points) return {type:'bars',points,title:'Your values'}
  if(/\bjdbc\s*template\b|\bspring\s+jdbc\b/i.test(question)) return {type:'jdbc'}
  if(/\b(?:big[\s-]?o|time complexity|quadratic growth)\b/i.test(question)) return {type:'growth'}
  if(/\b(?:stack|lifo)\b/i.test(question) && !/\b(?:full|tech|call|software)[ -]stack\b/i.test(question)) return {type:'stack'}
  if(/\b(?:queue|fifo)\b/i.test(question) && !/\bpriority\b/i.test(question)) return {type:'queue'}
  if(/\bpandas\b|\bgroupby\b/i.test(question)&&/\b(group\s*by|aggregation|grouping)\b/i.test(question))return {type:'groups'}
  if(/\bspring\s*(?:boot|initiali[sz]r)\b/i.test(question)&&!/\b(security|authentication|lifecycle)\b/i.test(question))
    return {type:/\b(request|rest|controller|endpoint|architecture)\b/i.test(question)?'rest':'boot'}
  for(const source of [question, reply]){
    for(const line of source.split('\n')){
      const steps=line.replace(/^\s*(?:flow(?:chart)?|diagram|process)\s*:\s*/i,'').replaceAll('**','').split(/\s*(?:->|→|⇒)\s*/).map(s=>s.trim())
      if(steps.length>=2 && steps.length<=7 && steps.every(s=>s.length>0 && s.length<=38 && !/[<>{}]/.test(s)))
        return {type:'flow',steps}
    }
  }
  // Use named concepts from the answer instead of prescribing a subject.
  if(reply && !reply.includes('```') && !/\b(steps?|process|workflow|cycle|stages?)\b/i.test(question)){
    const nodes=reply.split('\n').map(line=>line.replaceAll('**','').trim()
      .match(/^(?:[-*•]|\d+[.)])\s+([^:<>]{2,36}?)\s*(?::|[–—])\s+(.{5,200})$/))
      .filter(Boolean).map(([,name,detail])=>({name:name.trim(),detail}))
    if(nodes.length>=2 && nodes.length<=6 && new Set(nodes.map(n=>n.name.toLowerCase())).size===nodes.length)
      return {type:'concepts',nodes}
  }
  const numbered = [...reply.matchAll(/^\s*\d+[.)]\s+([^\n]+)/gm)]
    .map(match=>match[1].split(/:\s|\s[–—]\s/)[0].replaceAll('**','').trim())
  if(numbered.length >= 3 && numbered.length <= 7 &&
     numbered.every(step=>step && step.length<=40) &&
     /\b(steps?|process|workflow|flowchart|diagram|stages?|cycle|how)\b/i.test(question))
    return {type:'flow',steps:numbered}
  for(const block of reply.split(/\n\s*\n/)){
    const values=series(block.replace(/^[-*•] /gm,''))
    if(values) return {type:'bars',points:values,title:'Values from this answer'}
  }
}

// Parse only a small polynomial grammar. No expression evaluation.
export function functionPlot(text){
 const match=text.toLowerCase().replaceAll('²','^2').replaceAll('³','^3')
   .match(/(?:^|\s)(?:y|f\(x\))\s*=\s*([+-]?\s*\d{0,2}\s*\*?\s*x(?:\s*\^\s*[23])?(?:\s*[+-]\s*\d{1,3})?)\s*[.?!]?$/)
 if(!match)return
 const formula=match[1].replace(/\s/g,'')
 const parts=formula.match(/^([+-]?)(\d{0,2})\*?x(?:\^([23]))?([+-]\d+)?$/)
 if(!parts)return
 const factor=(parts[1]==='-'?-1:1)*Number(parts[2]||1)
 return Array.from({length:11},(_,i)=>{
   const x=i-5
   return {x,value:factor*x**Number(parts[3]||1)+Number(parts[4]||0),formula:'y = '+formula}
 })
}
