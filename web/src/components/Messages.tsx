// Текстовые компоненты PIKME features/assistant/components/Messages.
import React,{memo} from 'react'
import {Check,Copy} from 'lucide-react'
import {useCopied} from '../hooks/useCopied'

export function CopyText({content}:{content:string}){
  const {copied,copy}=useCopied()
  return <button onClick={()=>copy(content)} title="Скопировать"
    className="flex h-8 w-8 items-center justify-center rounded-lg text-neutral-500 hover:bg-white/10 hover:text-white">
    {copied?<Check size={14}/>:<Copy size={14}/>}
  </button>
}
export const UserMessage=memo(({content}:{content:string})=>
  <div className="group flex flex-col items-end gap-2 py-3">
    <div className="assistant-user-bubble max-w-[85%] whitespace-pre-wrap break-words rounded-3xl bg-white/10 px-4 py-2.5 text-[15px] leading-relaxed text-white">{content}</div>
    <div className="opacity-0 transition-opacity group-hover:opacity-100 focus-within:opacity-100"><CopyText content={content}/></div>
  </div>)
export const ThinkingIndicator=()=>
  <div role="status" className="flex items-center gap-2.5 py-4 text-sm">
    <span className="assistant-dot-grid" aria-hidden="true">
      {Array.from({ length: 9 }, (_, i) => (
        <i key={i} style={{ '--i': (i % 3) + Math.floor(i / 3) } as React.CSSProperties} />
      ))}
    </span>
    Ищу в правилах и законах…
  </div>
