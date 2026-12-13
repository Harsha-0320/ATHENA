// 20 ms mono PCM frames. Require sustained energy to ignore single clicks.
export function silenceTimer(onTimeout, clock=globalThis) {
  let timer, consecutive=0, heard=false
  function reset(){
    clock.clearTimeout(timer)
    timer=clock.setTimeout(()=>onTimeout(heard),10000)
  }
  reset()
  return {
    observe(frame){
      let energy=0
      for(const sample of frame) energy+=sample*sample
      const loud=energy/frame.length >= 180**2
      consecutive=loud ? consecutive+1 : 0
      if(consecutive>=3){
        heard=true
        reset()
      }
    },
    cancel(){clock.clearTimeout(timer)}
  }
}
