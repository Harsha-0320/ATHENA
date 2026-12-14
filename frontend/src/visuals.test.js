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

test('interactive teaching journeys, flow and bounded function plots',()=>{
 assert.equal(visualFor('Explain Spring Boot project creation','').type,'boot')
 assert.equal(visualFor('Spring Boot REST architecture','').type,'rest')
 assert.equal(visualFor('Explain Pandas GroupBy','').type,'groups')
 assert.deepEqual(visualFor('Draw a diagram','Flow: A -> B -> C').steps,['A','B','C'])
 assert.equal(visualFor('Plot y = x²','').plot[2].value,9)
 assert.equal(visualFor('Graph y = -2x + 1','').plot[7].value,-3)
 assert.equal(visualFor('Graph y = x^2; alert(1)',''),undefined)
 assert.equal(visualFor('Explain Pandas GroupBy without a diagram',''),undefined)
 assert.equal(visualFor('Draw a bar graph of A 4, B 8','').points[1].value,8)
})

test('answer-driven concept branches respect duplicates and text only',()=>{
 const text='- **Evaporation**: Water turns to vapor.\n- Condensation: Vapor cools to liquid.'
 assert.equal(visualFor('Explain the water changes',text).nodes[1].name,'Condensation')
 assert.equal(visualFor('Text only',text),undefined)
 assert.equal(visualFor('Explain',text.replace('Condensation','Evaporation')),undefined)
})
