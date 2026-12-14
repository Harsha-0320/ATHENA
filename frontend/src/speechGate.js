// Probe overlapping PCM windows on loopback. A failed probe leaves the energy gate in charge.
export function speechGate(probe){
 let busy=false, through=0, last=0
 return {
   observe(frames){
     const count=frames.length
     if(busy||count%15!==0)return
     busy=true
     const start=Math.max(count-90,0)
     probe(frames.slice(start)).then(end=>{
       if(!Number.isInteger(end)||end<0||end>count-start)return
       through=count
       if(end)last=Math.max(last,start+end)
     }).catch(()=>{}).finally(()=>{busy=false})
   },
   status(count){
     if(!through||count-through>25)return null
     return {last,quiet:count-last}
   }
 }
}
