// Pronunciation hints are applied only to speech, never to chat history.
export function spokenText(text) {
  return text
    .replace(/^\s*(?:#{1,6}|[-*•]|>)\s+/gm,'')
    .replace(/\[([^\]]+)\]\([^)]+\)/g,'$1')
    .replace(/[*]{2}|__|`/g,'')
    .replace(/\*([^*\n]+)\*/g,'$1')
    .replace(/^\s*(\d{1,3})[.)]\s+/gm,'Point $1, ')
    .replace(/\be\.g\./gi,'for example')
    .replace(/\bi\.e\./gi,'that is')
    .replace(/\bC\+\+/g,'C plus plus')
    .replace(/\bC#/g,'C sharp')
    .replace(/\b(Node|React|Vue)\.js\b/gi,'$1 dot J S')
    .replace(/\bJava\b/gi,'Java')
    .replace(/\bSpring[\s-]*Boot\b/gi,'Spring Boot')
    .replace(/\bJava\s+Spring Boot\b/g,'Java, Spring Boot')
    .replace(/\bSpring\s+Initializr\b/gi,'Spring Initializer')
    .replace(/\bMySQL\b/gi,'My S Q L')
    .replace(/\bFastAPI\b/gi,'Fast A P I')
    .replace(/\bjdbctemplate\b/gi,'J D B C Template')
    .replace(/\b(JDBC|SQL|API|HTTP|HTTPS|HTML|CSS|URL|CPU|GPU|LLM|JDK|JVM|IDE|DBMS|STT|TTS|AI)(s?)\b/g,
      (_,word,plural)=>word.split('').join(' ')+plural)
    .replace(/(?:->|→)/g,' then ')
    .replace(/\s+/g,' ').trim()
}

// Offsets always refer to the original stream, even when the spoken version expands.
export function boundary(text, done) {
  // A list heading is a useful first phrase, even before its explanation arrives.
  const heading=text.match(/^\s*(?:\*\*)?\d{1,3}[.)]\s+[^:\n.!?]{5,65}:(?:\*\*)?(?=\s)/)
  if(heading)return heading[0].length
  // Give a long opening clause to speech before the entire sentence is available.
  const clause=text.match(/^[^,.!?\n]{45,105},(?=\s)/)
  if(clause)return clause[0].length
  // Start long, unpunctuated passages at a word boundary while tokens arrive.
  if(text.length>180){
    const space=text.lastIndexOf(' ',180)
    if(space>80&&!/[.!?।]\s|\n/.test(text.slice(0,space))) return space+1
  }
  for(const match of text.matchAll(/\n+|[.!?।]["'”’)]*(?=\s)/g)){
    const end=match.index+match[0].length
    const prefix=text.slice(0,end)
    if(!match[0].startsWith('\n') && /(?:\b(?:e\.g|i\.e|Dr|Mr|Mrs|Ms|Prof|vs)|^\s*\d+)\.$/i.test(prefix)) continue
    if(/^\s*\*{1,2}\d+\.$/.test(prefix)) continue
    return end
  }
  return done ? text.length : 0
}
