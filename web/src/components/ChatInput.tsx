// Адаптация PIKME features/assistant/components/ChatInput для текстового RAG.
import {ArrowUp, LoaderCircle} from 'lucide-react'
import {useComposerLayout} from '../hooks/useComposerLayout'
import {CONTROL_SIZE_PX} from '../lib/composerMetrics'

export function ChatInput({busy, send, draft, setDraft}:{
  busy:boolean; send:(q:string)=>void; draft:string; setDraft:(s:string)=>void
}) {
  const {multiline,rowRef,tailRef,mirrorRef,textareaRef}=useComposerLayout(draft)
  const submit=()=>{
    if(!busy && draft.trim()){
      send(draft.trim())
    }
  }
  return <div className="composer">
    <div ref={mirrorRef} aria-hidden="true" className="pointer-events-none invisible absolute left-0 top-0 whitespace-pre-wrap break-words px-2 text-[16px] leading-6"/>
    <div ref={rowRef} className="flex flex-wrap items-center gap-x-1 gap-y-2">
      <textarea ref={textareaRef} value={draft} maxLength={600} rows={1}
        onChange={e=>setDraft(e.target.value)}
        onKeyDown={e=>{if(e.key==='Enter' && !e.shiftKey && !e.nativeEvent.isComposing){e.preventDefault();submit()}}}
        placeholder="Задай вопрос…" aria-label="Вопрос"
        style={{maxHeight:'40vh',order:multiline?1:2,flex:multiline?'1 1 100%':'1 1 0%'}}
        className="block min-w-0 resize-none break-words bg-transparent px-2 py-0 text-[16px] leading-6 text-white focus:outline-none"/>
      <div ref={tailRef} style={{order:3}} className="ml-auto flex items-center gap-3">
        <button onClick={submit} disabled={busy || !draft.trim()} title="Отправить" className="send"
          style={{height:CONTROL_SIZE_PX,width:CONTROL_SIZE_PX}}>
          {busy?<LoaderCircle className="animate-spin" size={18}/>:<ArrowUp size={21}/>}
        </button>
      </div>
    </div>
  </div>
}
