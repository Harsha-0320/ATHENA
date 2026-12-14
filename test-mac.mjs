// Start both ATHENA services first. No packages required.
import {spawnSync} from 'node:child_process'
const [mac, mode] = process.argv.slice(2)
if (!/^[a-z0-9_][a-z0-9_.-]*@[a-z0-9][a-z0-9.-]*$/i.test(mac || '')) {
  console.error('Usage: node test-mac.mjs username@mac-address')
  process.exit(1)
}
const check = mode === '--check'
const options = ['-N','-T','-o','ExitOnForwardFailure=yes','-o','ServerAliveInterval=20',
  '-R','127.0.0.1:5173:localhost:5173','-R','127.0.0.1:8000:127.0.0.1:8000']
if (!check) {
  try {
    const api = await fetch('http://127.0.0.1:8000/api/health',{signal:AbortSignal.timeout(5000)})
    const ui = await fetch('http://localhost:5173/',{signal:AbortSignal.timeout(5000)})
    if ((await api.json()).status !== 'online' || !ui.ok) throw Error()
  } catch {
    console.error('Start FastAPI on port 8000 and Vite on localhost port 5173 first.')
    process.exit(1)
  }
  console.log('After SSH connects, open http://127.0.0.1:5173 on the Mac. Stop with Ctrl+C.')
}
const result = spawnSync('ssh',[...(check?['-G']:[]),...options,mac],
  {stdio:check?'pipe':'inherit',encoding:'utf8'})
if (check) console.log(result.stdout?.split(/\r?\n/).filter(s=>/^(hostname|remoteforward|exitonforwardfailure) /.test(s)).join('\n'))
if (result.error) console.error(result.error.message)
process.exitCode = result.status ?? 1
