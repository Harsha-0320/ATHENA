// Each AudioWorklet packet holds 20 ms at 16 kHz. Use both audio time and a
// wall timer so stalled input and delayed batches cannot stretch the quiet tail.
export function silenceTimer(onTimeout, clock=globalThis) {
  let timer, consecutive=0, heard=false, quiet=0, done=false
  const levels=[]
  function finish(){
    if(done)return
    done=true
    clock.clearTimeout(timer)
    onTimeout(heard)
  }
  function reset(){
    quiet=0
    clock.clearTimeout(timer)
    timer=clock.setTimeout(finish,3000)
  }
  reset()
  return {
    observe(frame,state=null){
      if(done)return false
      let energy=0,sum=0
      for(const sample of frame){energy+=sample*sample;sum+=sample}
      const rms=Math.sqrt(Math.max(0,energy/frame.length-(sum/frame.length)**2))
      levels.push(rms)
      if(levels.length>35)levels.shift()
      // Reject a steady fan/hum even if its level exceeds the minimum threshold.
      // Adapt independently on each recording, without calibrating on prior turns.
      const floor=[...levels].sort((a,b)=>a-b)[Math.floor(levels.length*.2)]
      const recent=levels.slice(-6)
      const varying=Math.max(...recent)>1.18*Math.min(...recent)
      const loud=rms>=180 && (rms>floor*1.45 || (varying && rms>=Math.max(...recent)*.35))
      consecutive=loud ? consecutive+1 : 0
      if(state){
        if(state.last)heard=true
        if(state.quiet<25){reset();return false}
        return false
      }
      if(consecutive>=3){
        heard=true
        reset()
        return true
      }
      if(++quiet>=150)finish()
      return false
    },
    cancel(){done=true;clock.clearTimeout(timer)}
  }
}
