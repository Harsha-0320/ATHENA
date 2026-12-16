// Authored study prompts for completed answers when the model omits its own.
export function nextStep(data, request, previous=''){
  if(data.mode!=='ai'||data.limited||data.repeated)return ''
  const answer=data.reply.trim()
  if(!answer||answer.split('\x60\x60\x60').length%2===0||/\?[\s*"’”')]*$/.test(answer))return ''
  if(/\b(?:stop|bye|goodbye|thanks|thank you|that's all|no (?:more )?(?:questions|follow[- ]?ups?)|only|exactly|without asking|don't ask|do not ask|just (?:tell|show|give)|quiz|test me|json|brief|short|(?:one|two|three|single|\d+) (?:words?|sentences?|lines?))\b/i.test(request))return ''
  const prompts=[]
  if(/\bgroupby\b/i.test(answer))prompts.push('Would you like to compare totals and averages for the same groups?')
  if(/\x60\x60\x60/.test(answer))prompts.push('Which part of the code would you like to trace together?')
  if(data.sources?.length)prompts.push('Would you like to work through an example from the cited material?')
  if(/\b(step 1|first,|1\. )/i.test(answer))prompts.push('Which step would you like to try together?')
  prompts.push('What would you like to explore further?', 'Would a worked example help?', 'How would you like to apply this?')
  return prompts.find(q=>!previous.includes(q))||prompts[0]
}
