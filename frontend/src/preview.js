const speakers = {
  Male: /\b(David|Mark|George|Ravi|James|Guy|Ryan|Arjun)\b/i,
  Female: /\b(Zira|Hazel|Heera|Susan|Jenny|Aria|Sonia|Neerja)\b/i,
  Neutral: /\bNeutral\b/i
}

export function chooseVoice(voices, prefs) {
  const explicit = voices.find(v => v.voiceURI === prefs.voice)
  const english = voices.filter(v => /^en(-|$)/i.test(v.lang))
  const local = english.filter(v => v.localService)
  const matches = v => speakers[prefs.identity]?.test(v.name)
  const match = local.find(matches) || english.find(matches)
  const base = prefs.identity === 'Neutral' && local.find(v => /Hazel/i.test(v.name))
  const voice = explicit || match || base || local.find(v => v.default) || local[0]
  const approximate = !explicit && !match
  const pitch = approximate ? ({Male:.75, Female:1.25, Neutral:1}[prefs.identity] ?? 1) : 1
  return {voice, pitch, approximate}
}

export function createPreview(synth, Utterance, report) {
  let current, timer
  function stop(message = '') {
    const active = current
    current = null
    clearTimeout(timer)
    if (active) synth.cancel()
    report(false, message)
  }

  function play(text, prefs, onFinished) {
    stop()
    if (!synth || !Utterance) {
      report(false, 'Speech unavailable. Try Chrome or Edge.')
      return
    }
    const voices = synth.getVoices()
    const {voice, pitch, approximate} = chooseVoice(voices, prefs)
    function start(voice, retry = false) {
      const u = new Utterance(text.replace(/\bJava\b/gi,'Jahvah'))
      current = u
      if (voice) {
        u.voice = voice
        u.lang = voice.lang
      }
      u.pitch = pitch
      u.rate = {Slow: .65, Medium: 1.25, Fast: 1.6}[prefs.pace] ?? 1
      // Give the voice a little more articulation time for framework names.
      if (/\b(?:Java|Spring Boot|Spring Initializer)\b/i.test(text)) u.rate *= 0.9
      u.volume = 1
      const name = voice?.name || 'browser default'
      const prefix = retry ? 'Retrying. ' : approximate ? 'Approximate voice. ' : ''
      report(false, prefix + 'Starting ' + name + '...')
      function fail(reason) {
        if (current !== u) return
        stop()
        if (!prefs.language && !retry && reason !== 'not-allowed') {
          start(chooseVoice(voices.filter(v => v !== voice && v.localService), {...prefs,voice:''}).voice, true)
        } else {
          report(false, 'Speech failed (' + reason + '). Check site sound permissions and audio output.')
        }
      }
      u.onstart = () => {
        if (current !== u) return
        clearTimeout(timer)
        report(true, prefix + 'Playing ' + name)
      }
      u.onend = () => {
        if (current !== u) return
        clearTimeout(timer)
        current = null
        report(false, prefix + 'Speech finished using ' + name + '.')
        onFinished?.()
      }
      u.onerror = event => fail(event.error)
      timer = setTimeout(() => fail('voice did not start'), 5000)
      try {
        if (synth.paused) synth.resume()
        synth.speak(u)
      } catch (error) {
        fail(error.name)
      }
    }
    start(voice)
  }
  return {play, stop}
}
