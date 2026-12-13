import test from 'node:test'
import assert from 'node:assert/strict'
import {series,visualFor} from './visuals.js'

test('lesson types and opt-out',()=>{
 for(const [q,type] of [['Explain Spring JDBC Template','jdbc'],['LIFO','stack'],['Explain a queue','queue'],['Big O','growth']]){
   assert.equal(visualFor(q,'').type,type)
 }
 assert.equal(visualFor('Explain a stack in text only',''),undefined)
 assert.equal(visualFor('Explain full stack',''),undefined)
})

test('bars preserve input, units and decimals',()=>{
 assert.deepEqual(series('Chart: Java 4.5 ms, Python 10 ms'),[
  {label:'Java',value:4.5,unit:'ms'},{label:'Python',value:10,unit:'ms'}
 ])
 for(const input of ['A 4 ms, B 7 kg','A -4, B 7','A 0, B 0','A 1, A 2','A 4, B NaN'])
   assert.equal(series(input),undefined)
})
test('extract process and numeric data from answers',()=>{
 assert.deepEqual(visualFor('How does it work?', 'Client -> Server -> Database').steps,['Client','Server','Database'])
 assert.equal(visualFor('Compare','A: 2\nB: 4').points[1].value,4)
})
