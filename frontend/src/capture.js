// The browser resamples the microphone to the recognizer's 16 kHz rate.
class Capture extends AudioWorkletProcessor {
  buffer = new Int16Array(320)
  used = 0
  process(inputs) {
    for (const sample of inputs[0]?.[0] || []) {
      this.buffer[this.used++] = Math.max(-32768, Math.min(32767, sample * 32768))
      if (this.used === this.buffer.length) {
        this.port.postMessage(this.buffer)
        this.used = 0
      }
    }
    return true
  }
}
registerProcessor('athena-capture', Capture)
