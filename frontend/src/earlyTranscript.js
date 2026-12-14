// Start at most one speculative decode during the quiet tail. If speech resumes,
// serialize the complete recording behind it so the single recognizer isn't busy.
export function earlyTranscript(decode){
  let pending, through=0
  return {
    observe(frames,lastSpeech){
      if(!pending&&lastSpeech>0&&frames.length-lastSpeech>=40){
        through=lastSpeech
        pending=decode(frames.slice(0,lastSpeech+25)).then(text=>({text}),error=>({error}))
      }
    },
    async finish(frames,lastSpeech){
      if(pending){
        const result=await pending
        if(lastSpeech===through){
          if(result.error)throw result.error
          return result.text
        }
      }
      return decode(frames.slice(0,lastSpeech+25))
    }
  }
}
