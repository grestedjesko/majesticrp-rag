import {useEffect,useState} from 'react'

// Ответ уже проверен сервером. Как в PIKME, большой остаток выводим быстрее.
export function useTyping(text:string,animate:boolean){
  const [visible,setVisible]=useState(()=>animate && !matchMedia('(prefers-reduced-motion: reduce)').matches?'':text)
  useEffect(()=>{
    if(!animate || matchMedia('(prefers-reduced-motion: reduce)').matches){
      setVisible(text)
      return
    }
    const letters=Array.from(text)
    let shown=0
    const start=performance.now()
    const duration=Math.min(2400,letters.length*14)
    function tick(now:number){
      const progress=Math.min(1,Math.max(0,now-start)/duration)
      const end=Math.max(1,Math.ceil(letters.length*progress))
      if(end>shown){
        setVisible(letters.slice(0,end).join(''))
        shown=end
      }
      if(shown<letters.length)frame=requestAnimationFrame(tick)
    }
    let frame=requestAnimationFrame(tick)
    return ()=>cancelAnimationFrame(frame)
  },[text,animate])
  return visible
}
