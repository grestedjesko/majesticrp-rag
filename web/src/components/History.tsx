import {Trash2} from 'lucide-react'
import type {Chat} from '../lib/history'

function dayLabel(time:number){
  const day=new Date()
  day.setHours(0,0,0,0)
  if(time>=day.getTime())return 'Сегодня'
  day.setDate(day.getDate()-1)
  if(time>=day.getTime())return 'Вчера'
  day.setDate(day.getDate()-5)
  if(time>=day.getTime())return 'Последние 7 дней'
  return 'Ранее'
}

export function History({chats,active,select,remove,failed}:{
  chats:Chat[];active:string|null;select:(id:string)=>void;remove:(id:string)=>void;failed:boolean
}){
  return <aside id="history" aria-label="История диалогов">
    <h2>Диалоги</h2>
    {failed && <p role="alert">Не удалось обновить историю в браузере.</p>}
    {!chats.length && <p>Пока нет диалогов</p>}
    {chats.map(({id,updated,turns},i)=>{
      const label=dayLabel(updated)
      const title=turns[0].q
      return <div key={id}>
        {(!i || dayLabel(chats[i-1].updated)!==label) && <h3>{label}</h3>}
        <div className={'history-row'+(id===active?' active':'')}>
          <button className="history-title" title={title} aria-current={id===active?'page':undefined}
            onClick={()=>select(id)}>{title}</button>
          <button className="history-remove" aria-label={'Удалить диалог «'+title+'»'} title="Удалить диалог"
            onClick={()=>{if(window.confirm('Удалить диалог «'+title+'»?'))remove(id)}}><Trash2 size={15}/></button>
        </div>
      </div>
    })}
  </aside>
}
