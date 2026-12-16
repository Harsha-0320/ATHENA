import test from 'node:test'
import assert from 'node:assert/strict'
import {nextStep} from './engagement.js'

test('authored prompts respect the answer and avoid immediate repetition',()=>{
  const data={mode:'ai',reply:'GroupBy partitions rows.'}
  const q=nextStep(data,'Explain grouping')
  assert.match(q,/averages.*\?$/)
  assert.notEqual(nextStep(data,'Explain grouping',q),q)
  assert.equal(nextStep({...data,reply:'**Try grouping by city?**'},'Explain grouping'),'')
  for(const request of ['Code only','No follow-ups','Explain in two sentences','Quiz me'])
    assert.equal(nextStep(data,request),'')
  for(const change of [{limited:true},{repeated:true},{mode:'weather'},{mode:'retrieval'}])
    assert.equal(nextStep({...data,...change},'Explain grouping'),'')
})
