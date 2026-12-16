import {useEffect,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ArrowUpRight,BookOpen,CarFront,ChevronRight,MapPin,PanelLeft,Plus,Scale,MessagesSquare,SlidersHorizontal} from 'lucide-react'
import {HeroGlow} from './components/HeroGlow'
import {ChatInput} from './components/ChatInput'
import {UserMessage,CopyText,ThinkingIndicator} from './components/Messages'
import '@fontsource-variable/manrope'
import logo from './majestic.svg'
import './style.css'

import {History} from './components/History'
import {loadChats,storeChat,removeChat,type Chunk,type Result,type Turn,type Chat} from './lib/history'
import {useTyping} from './hooks/useTyping'
const examples=[
  {icon:MessagesSquare,q:'Что такое ДБ?'},
  {icon:CarFront,q:'Сколько можно ехать по городу?'},
  {icon:Scale,q:'Что по 15.5 УК?'},
  {icon:BookOpen,q:'Можно ли грабить в зелёной зоне?'}
]

function Mark(){
  return <><img src={logo} alt="Majestic" width="120" height="32"/><b>AI</b></>
}

function sources(rows:Chunk[], citations:string[]){
  const docs=new Map<string,{title:string;parts:Set<string>}>()
  for(const row of rows){
    if(!row.source_url || !citations.includes(row.chunk_id))continue
    const doc=docs.get(row.source_url)??{title:row.title||'Источник',parts:new Set<string>()}
    const body=row.text.replace(/^\[[^\n]*\]\s*/, '')
    const clause=body.match(/^(Статья\s+)?(\d+(?:\.\d+)*)\.?(?=\s|$)/i)
    if(clause)doc.parts.add((clause[1]?'ст. ':'п. ')+clause[2])
    else if(row.section)doc.parts.add(row.section)
    docs.set(row.source_url,doc)
  }
  return [...docs]
}

function duration(ms:number){
  return ms<1000?Math.round(ms)+' мс':(ms/1000).toFixed(2)+' с'
}

function Answer({r,animate,home}:{r:Result;animate:boolean;home:()=>void}){
  const visible=useTyping(r.answer,animate)
  const typing=visible!==r.answer
  const {trace:t,context:c,generation:g}=r
  const refs=sources(c.selected,r.citations)
  const preparation=t.calls?.reduce((total,call)=>total+call.latency_ms,0)??0
  return <article>
    <button className="signature" onClick={home} aria-label="На главную"><Mark/></button>
    <p className="response" aria-busy={typing}>{visible}</p>
    {!typing && <>
    {refs.map(([url,doc])=><a key={url} href={url} target="_blank" rel="noreferrer" className="source">
      <BookOpen size={16}/><span>{doc.title}{doc.parts.size>0?' · '+[...doc.parts].join(', '):''}</span><ArrowUpRight size={16}/>
    </a>)}
    <details className="pipeline">
      <summary><SlidersHorizontal size={15}/>Как получен ответ <ChevronRight size={15}/><span>{r.seconds} с</span></summary>
      <section>
        <h3>Поиск · {t.route}</h3>
        <p>Локальный поиск {duration(Math.max(0,t.ms-preparation))}
          {preparation>0 && <> · Подготовка запроса через LLM {duration(preparation)}</>}
          {g.latency_ms!==undefined && <> · Ответ LLM {duration(g.latency_ms)}</>}
        </p>
        {t.score!==undefined && <p>FRIDA {t.score.toFixed(3)} · порог {t.threshold}</p>}
        {t.queries.filter(q=>q!==r.question).map(q=><p key={q}>{t.route==='HyDE'?'Гипотеза для поиска: ':''}{q}</p>)}
        {t.pool && <p>До переранжирования — {t.pool.length} кандидатов</p>}
        {r.candidates.map((x,i)=><details key={x.chunk_id}>
          <summary>{x.old_rank ? x.old_rank+' → ':''}{i+1}. {x.text.split('\n')[0]}{(x.reranker_score??x.score)!==undefined && ' · '+(x.reranker_score??x.score)?.toFixed(3)}</summary>
          <p>{x.chunk_id}</p><p>{x.text}</p>
        </details>)}
        <h3>Контекст · {c.used} из {c.budget} слов</h3>
        <p>Убрано дублей — {c.removed.length} · за пределами бюджета — {c.dropped.length}</p>
        {[...c.removed,...c.dropped].map(id=><p key={id}>{id}</p>)}
        {c.selected.map(x=><details key={x.chunk_id}>
          <summary>{c.origins[x.chunk_id]} · {x.title} · №{x.chunk_id.split('::').pop()}{r.citations.includes(x.chunk_id)?' · в ответе':''}</summary>
          <p>{x.text}</p>
        </details>)}
        {g.input_tokens!==undefined && <p>Токены модели · вход {g.input_tokens} · выход {g.output_tokens}</p>}
      </section>
    </details>
    <CopyText content={r.answer}/>
    </>}
  </article>
}

function App(){
  const [{chats,failed},setHistory]=useState(loadChats)
  const [active,setActive]=useState<string|null>(null)
  const [typing,setTyping]=useState<string|null>(null)
  const [compact,setCompact]=useState(()=>matchMedia('(max-width: 900px)').matches)
  const [open,setOpen]=useState(!compact)
  const requests=useRef(new Map<string,AbortController>())
  const turns=chats.find(c=>c.id===active)?.turns??[]
  const page=useRef<HTMLDivElement>(null)
  const follow=useRef(true)
  const [draft,setDraft]=useState('')
  const [offline,setOffline]=useState(false)
  const key=useRef('')
  const pending=useRef('')
  const dialog=useRef<HTMLDialogElement>(null)
  const [needsKey,setNeedsKey]=useState(false)
  const last=useRef<HTMLDivElement>(null)
  const busy=turns.some(t=>!t.error&&!t.result)
  const empty=!turns.length
  useEffect(()=>{
    fetch('/api/info').then(r=>r.json()).then(data=>{
      setNeedsKey(data.needs_key)
    }).catch(()=>setOffline(true))
  },[])
  useEffect(()=>{
    const media=matchMedia('(max-width: 900px)')
    const resize=()=>{setCompact(media.matches);setOpen(!media.matches)}
    const close=(e:KeyboardEvent)=>{if(e.key==='Escape' && media.matches)setOpen(false)}
    media.addEventListener('change',resize)
    window.addEventListener('keydown',close)
    return ()=>{
      media.removeEventListener('change',resize)
      window.removeEventListener('keydown',close)
    }
  },[])
  useEffect(()=>{
    const el=page.current!
    follow.current=true
    el.scrollTop=el.scrollHeight
    const turn=last.current
    if(!turn)return
    const observer=new ResizeObserver(()=>{
      if(follow.current && !turn.querySelector('details[open]'))el.scrollTop=el.scrollHeight
    })
    observer.observe(turn)
    return ()=>observer.disconnect()
  },[active,turns.length])
  function select(id:string|null){
    setActive(id)
    setTyping(null)
    setDraft('')
    if(compact)setOpen(false)
  }
  function home(){select(null)}
  function remove(id:string){
    try{removeChat(id)}catch{
      setHistory(current=>({...current,failed:true}))
      return
    }
    requests.current.get(id)?.abort()
    requests.current.delete(id)
    setHistory(current=>({...current,chats:current.chats.filter(c=>c.id!==id)}))
    if(active===id)home()
  }
  function update(chat:Chat,save:boolean){
    let error=false
    if(save){
      try{storeChat(chat)}catch{error=true}
    }
    setHistory(current=>({
      chats:[chat,...current.chats.filter(c=>c.id!==chat.id)],
      failed:current.failed || error
    }))
  }
  async function send(q:string){
    if(busy)return
    if(needsKey && !key.current){
      pending.current=q
      dialog.current?.showModal()
      return
    }
    if(q===draft.trim())setDraft('')
    const id=active??crypto.randomUUID()
    const turn:Turn={id:crypto.randomUUID(),q}
    const controller=new AbortController()
    requests.current.set(id,controller)
    setActive(id)
    setTyping(turn.id)
    update({id,updated:Date.now(),turns:[...turns,turn]},false)
    function finish(completed:Turn){
      if(controller.signal.aborted)return
      requests.current.delete(id)
      update({id,updated:Date.now(),turns:[...turns,completed]},true)
    }
    try{
      const response=await fetch('/api/ask',{signal:controller.signal,method:'POST',headers:{'Content-Type':'application/json',...(key.current?{Authorization:'Bearer '+key.current}:{})},body:JSON.stringify({question:q})})
      setOffline(false)
      const data=await response.json()
      if(response.status===401 && (needsKey || !key.current)){key.current='';setNeedsKey(true)}
      if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:'Проверь длину вопроса.')
      finish({...turn,result:data})
    }catch(e){
      finish({...turn,error:e instanceof TypeError?'Нет связи с сервером.':String(e).replace('Error: ','')})
    }
  }
  return <>
    <dialog ref={dialog} onCancel={()=>{pending.current='';dialog.current?.querySelector('form')?.reset()}}>
      <form autoComplete="off" onSubmit={e=>{
        e.preventDefault()
        key.current=String(new FormData(e.currentTarget).get('token')||'').trim()
        e.currentTarget.reset()
        dialog.current?.close()
        const q=pending.current
        pending.current=''
        if(q)void send(q)
      }}>
        <h2>Ключ OpenRouter</h2>
        <p>Ключ останется в этой вкладке до перезагрузки. Запросы к Gemini оплачиваются с твоего счёта OpenRouter.</p>
        <input autoFocus required name="token" type="password" aria-label="Ключ OpenRouter" placeholder="sk-or-…" autoComplete="off"/>
        <div className="flex items-center gap-3">
          <button type="button" onClick={()=>{pending.current='';dialog.current?.querySelector('form')?.reset();dialog.current?.close()}}>Отмена</button>
          <button className="new" type="submit">Отправить вопрос</button>
        </div>
      </form>
    </dialog>
    <header>
      <button className="menu" onClick={()=>setOpen(!open)} aria-expanded={open} aria-label="История диалогов" aria-controls="history"><PanelLeft size={20}/></button>
      <button className="brand" onClick={home} aria-label="На главную"><Mark/></button>
      <div className="server"><MapPin size={15}/>New York</div>
      <button className="new" onClick={()=>{home();if(!compact)document.querySelector('textarea')?.focus()}}><Plus size={18}/>Новый чат</button>
    </header>
    <div className="workspace">
      {open && <>
        {compact && <button className="backdrop" aria-label="Закрыть историю" onClick={()=>setOpen(false)}/>}
        <History chats={chats} active={active} failed={failed} select={select} remove={remove}/>
      </>}
      <div className="page" ref={page} onScroll={e=>{
        const el=e.currentTarget
        follow.current=el.scrollHeight-el.scrollTop-el.clientHeight<70
      }}>
    <main className={empty?'empty':'conversation'}>
      {empty?<div className="welcome">
        <h1>Что хочешь <em>узнать?</em></h1>
        <p>Помогу разобраться в правилах Majestic RP и законах штата San Andreas</p>
      </div>:<div className="thread">
        {turns.map((t,i)=><div className="turn" key={t.id} ref={i===turns.length-1?last:null}>
          <UserMessage content={t.q}/>
          {t.result?<Answer r={t.result} animate={typing===t.id} home={home}/>:t.error?<p role="alert">{t.error} <button className="retry" onClick={()=>send(t.q)}>Повторить</button></p>:<ThinkingIndicator/>}
        </div>)}
      </div>}
      <div className="bottom">
        <div className="composer-wrap">
          <HeroGlow/>
          <ChatInput draft={draft} setDraft={setDraft} busy={busy} send={send}/>
        </div>
        {empty && <div className="examples">{examples.map(({icon:Icon,q})=>
          <button key={q} onClick={()=>send(q)}><Icon size={16}/>{q}</button>)}</div>}
      </div>
    </main>
      </div>
    </div>
    {offline && <p className="text-center pb-4 text-sm" role="alert">Нет связи с сервером</p>}
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
