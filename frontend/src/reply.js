import {spokenText,boundary} from './pronunciation.js'
// Decode complete events even if the network splits a JSON line.
export async function readReply(response, onText) {
  if (!response.headers?.get('content-type')?.includes('application/x-ndjson')) {
    return response.json()
  }
  let buffer = '', reply = ''
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  try {
    while (true) {
      const {value, done} = await reader.read()
      if (done) throw new Error('Incomplete reply')
      buffer += value
      const lines = buffer.split('\n')
      buffer = lines.pop()
      for (const line of lines) {
        const event = JSON.parse(line)
        if (event.error) return {detail:event.error}
        if (event.done) return {mode:'ai', reply, streamed:true,lesson:event.lesson,repeated:event.repeated, limited:!!event.limited,source:event.source,sources:event.sources}
        reply += event.text
        onText(reply)
      }
    }
  } finally {
    await reader.cancel()
  }
}

// Speak completed sentences in order while the remaining text arrives.
export function narration(player, prefs) {
  let offset = 0, playing = false, stopped = false
  const pending = []
  function next() {
    if (playing || stopped || !pending.length) return
    playing = true
    player.play(pending.shift(), prefs, () => {
      playing = false
      next()
    })
  }
  function push(reply, done = false) {
    if (stopped) return
    reply = reply.trimStart()
    while (offset < reply.length) {
      const rest = reply.slice(offset)
      const end = boundary(rest,done)
      if (!end) break
      offset += end
      const sentence = spokenText(rest.slice(0,end))
      if (sentence && /[\p{L}\p{N}]/u.test(sentence)) {
        if (player.enqueue) player.enqueue(sentence,prefs)
        else pending.push(sentence)
      }
    }
    next()
  }
  return {push, stop(){ stopped = true; pending.length = 0; player.stop() }}
}
