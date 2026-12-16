export type Chunk={chunk_id:string;text:string;title?:string;source_url?:string;section?:string;score?:number;reranker_score?:number;old_rank?:number}
export type Result={question:string;answer:string;seconds:number;citations:string[];generation:{latency_ms?:number;input_tokens?:number;output_tokens?:number;status:string}
  trace:{route:string;score?:number;threshold?:number;calls?:{latency_ms:number}[];queries:string[];ms:number;pool?:string[]}
  context:{mode:string;selected:Chunk[];used:number;budget:number;removed:string[];dropped:string[];origins:Record<string,string>}
  candidates:Chunk[]}
export type Turn={id:string;q:string;result?:Result;error?:string}
export type Chat={id:string;updated:number;turns:Turn[]}

// Отдельная запись для каждого диалога. Ключ OpenRouter сюда не попадает.
const prefix='majestic:chat:v1:'
export function loadChats(){
  const chats:Chat[]=[]
  let failed=false
  try{
    for(const key of Object.keys(localStorage)){
      if(!key.startsWith(prefix))continue
      try{
        const chat:Chat=JSON.parse(localStorage.getItem(key)!)
        if(prefix+chat.id===key && chat.turns?.length && chat.turns.every(t=>t.result || t.error))chats.push(chat)
      }catch{failed=true}
    }
  }catch{failed=true}
  return {chats:chats.sort((a,b)=>b.updated-a.updated),failed}
}
export function storeChat(chat:Chat){
  localStorage.setItem(prefix+chat.id,JSON.stringify(chat))
}
export function removeChat(id:string){
  localStorage.removeItem(prefix+id)
}
