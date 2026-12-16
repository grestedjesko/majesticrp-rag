"""Rebuild the standalone Colab from the same functions as FastAPI."""
import json
from pathlib import Path
from textwrap import dedent

root = Path(__file__).resolve().parents[1]
cells = []
def add(text, kind='code'):
    cell = dict(cell_type=kind, id=f'project-{len(cells)}', metadata={},
                source=dedent(text).strip().splitlines(True))
    if kind == 'code':
        cell.update(outputs=[], execution_count=None)
    cells.append(cell)

def md(text):
    add(text, 'markdown')

md("""# Занятие 10. Сборка контекста

Поиск и модель оставил как в бейзлайне. Меняю только то, какие чанки отдаю в LLM.""")
md("## Установка и данные")
add("""%pip -q install "sentence-transformers>=3,<6" "transformers>=4.45,<5" sentencepiece "rank-bm25==0.2.2" "pydantic>=2,<3" """)
add("""
import os
from pathlib import Path
import pandas as pd
from IPython.display import display
from tqdm.auto import tqdm
from google.colab import drive, userdata

DATA = Path.cwd()
for directory in (DATA / 'data', DATA.parent / 'data'):
    if (directory / 'final_chunks.json').is_file():
        DATA = directory
        break
if not (DATA/'final_chunks.json').is_file():
    drive.mount('/content/drive')
    DATA = Path('/content/drive/MyDrive/RAG')
os.environ['OPENROUTER_API_KEY'] = userdata.get('OPENROUTER_API_KEY')
os.environ['LLM_MODEL'] = 'google/gemini-3.8-flash'
pd.set_option('display.max_colwidth', 110)
pd.set_option('display.max_rows', 125)
""")
source = (root/'backend'/'rag.py').read_text()
bounds = [0]+[source.index(k) for k in ('def rrf(', 'request_key =', 'MY_THRESHOLD =', 'def passage(', 'def generate_answer(')]+[len(source)]
titles = ['Модели и поиск', None, 'LLM', 'Пайплайн', 'Сборка контекста', None]
for title, a, b in zip(titles,bounds,bounds[1:]):
    if title:
        md('## '+title)
    if title == 'Сборка контекста':
        md("""Раньше отдавал в LLM 5 чанков. Теперь сравню 3 варианта на одной выдаче.

- A — беру первые 3
- B — сначала убираю дубли, потом беру 3
- C — как B, но после каждого чанка пробую добавить следующий из того же раздела

На все варианты по 320 слов. Прямые ссылки на статью во всех вариантах возвращают статью целиком с отдельным бюджетом.""")
    add(source[a:b])
    if a==0:
        add("""
        setup(DATA)
        print('FRIDA:', frida.device, '• матрица:', my_emb.shape)
        corpus = pd.DataFrame(my_chunks)
        print('Повторов внутри документа:', corpus.duplicated(['source', 'text']).sum())
        display(corpus.groupby('method').agg(документов=('source','nunique'), фрагментов=('chunk_id','size')))
        """)
md("## Вопросы")
add((root/'evaluation'/'questions.py').read_text())
add("""
tests = cases(my_by_id)
assert len(tests) == len({q for q, _, _ in tests}) == 40
display(pd.Series([group for _, group, _ in tests]).value_counts().to_frame('вопросов'))
search_cache, answer_cache = {}, {}
""")
md("## Проверка на всех вопросах")
add("""
for q, group, gold in tqdm(tests):
    if q not in search_cache:
        search_cache[q] = retrieve(q)

def coverage(ids, gold):
    return sum(bool(set(ids).intersection(group)) for group in gold)

def rank(ids, gold):
    return next((i for i, cid in enumerate(ids[:5], 1) if cid in gold[0]), None) if len(gold)==1 else None

search_rows = []
for q, group, gold in tests:
    found, t = search_cache[q]
    ids = [r['chunk_id'] for r in found]
    if 'dense' not in t:
        dense = my_dense_search(q)
        t.update(dense=[r['chunk_id'] for r in dense], score=dense[0]['score'])
    search_rows.append({'вопрос':q,'тип':group,'маршрут':t['route'],'score':round(t['score'],4),
                        'FRIDA':rank(t['dense'],gold),'пайплайн':rank(ids,gold),
                        'покрыто':f'{coverage(ids,gold)}/{len(gold)}' if gold else '—',
                        'поиск, мс':t['ms']})
search = pd.DataFrame(search_rows)
display(search)
simple = search[search.тип == 'простые']
display(pd.DataFrame({name:{**{f'Hit@{k}':(simple[name].fillna(99)<=k).mean() for k in (1,3,5)},
                              'MRR@5':(1/simple[name]).fillna(0).mean()}
                      for name in ['FRIDA','пайплайн']}).T.round(3))
display(pd.crosstab(search.тип, search.маршрут))
""")
md("## Сколько нужных чанков попало в контекст")
add("""
packages, rows = {}, []
for q, group, gold in tests:
    for mode in 'ABC':
        p = packages[q,mode] = make_context(search_cache[q][0], mode)
        if not gold:
            continue
        hits = coverage(p['origins'],gold)
        rows.append(dict(вопрос=q, тип=group, режим=mode, фактов=hits, нужно=len(gold),
                         все=int(hits==len(gold)), слов=p['used'], дублей=len(p['removed']),
                         соседей=list(p['origins'].values()).count('сосед'), пропущено=len(p['dropped'])))
comparison = pd.DataFrame(rows)
summary = comparison.groupby('режим').agg({'все':'sum','фактов':'sum','нужно':'sum','слов':'mean',
                                           'дублей':'sum','соседей':'sum','пропущено':'sum'}).round(1)
display(summary)
display(comparison.groupby(['тип','режим']).agg(полностью=('все','sum'), всего=('все','size'), слов=('слов','mean')).round(1))
wide = comparison.pivot(index='вопрос', columns='режим', values='фактов')
display(wide.join(comparison.groupby('вопрос').нужно.first()))
""")
md("## Что нашёл и что отдал в LLM")
add("""
def inspect_case(i):
    q, _, gold = tests[i]
    found, trace = search_cache[q]
    print(q, '•', trace['route'], '•', trace['queries'])
    print('Эталонные группы:', gold)
    display(pd.DataFrame([{'ID':r['chunk_id'], 'ранг':i, 'до rerank':r.get('old_rank'),
        'score':r.get('reranker_score',r.get('score')), 'текст':r['text'][:160]} for i,r in enumerate(found,1)]))
    for mode in 'ABC':
        p = packages[q, mode]
        print(mode, p['used'], '/', p['budget'], 'слов • дубли', p['removed'], '• вне бюджета',p['dropped'])
        with pd.option_context('display.max_colwidth', None):
            display(pd.DataFrame([{'откуда':p['origins'][r['chunk_id']], **passage(r)} for r in p['selected']]))
changed = wide[wide.A != wide.C].index.tolist()
inspect_case(next((i for i,(q,_,_) in enumerate(tests) if q in changed), 25))
""")
md("## Ответы и ссылки")
add("""
def cache_key(q,p):
    return (q,tuple(p['origins']))
print('Уникальных генераций без учёта повторных попыток:',
      len({cache_key(q,p) for (q,m),p in packages.items() if p['selected']} - answer_cache.keys()))
""")
add("""
answers = []
for q, group, gold in tqdm(tests):
    for mode in 'ABC':
        p = packages[q,mode]
        key = cache_key(q,p)
        if key not in answer_cache:
            answer_cache[key] = generate_answer(q,p)
        answer, ids, meta = answer_cache[key]
        error = meta['status']=='fallback' or meta.get('valid') is False
        state = 'ошибка' if error else ('ответ' if ids else 'отказ')
        answers.append({'вопрос':q,'тип':group,'режим':mode,'статус':state,'ответ':answer,
                        'ссылки':', '.join(ids), 'валидны':meta.get('valid') if ids or error else None,
                        'все источники':int(coverage(ids,gold)==len(gold)) if gold else None,
                        'токены вход':meta.get('input_tokens',0),'токены выход':meta.get('output_tokens',0)})
results = pd.DataFrame(answers)
display(pd.crosstab([results.тип,results.режим], results.статус))
display(results.groupby('режим')[['все источники','токены вход','токены выход']].mean().round(2))
with pd.option_context('display.max_colwidth',None):
    display(results[['вопрос','режим','статус','ответ','ссылки','валидны']])
""")
md("## Вывод")
add("""
best = summary.sort_values(['все','фактов','слов'],ascending=[False,False,True]).index[0]
print(f"Выбрал {best}. Все нужные чанки попали в контекст в {summary.loc[best,'все']} вопросах из {len(wide)}.")
print(f"Убрал дублей в B: {summary.loc['B','дублей']}. Изменился результат по {(wide.B != wide.A).sum()} вопросам.")
print(f"С соседями нашёл больше нужных чанков в {(wide.C>wide.B).sum()} вопросах, меньше в {(wide.C<wide.B).sum()}.")
print(f"Средняя длина B и C в словах: {summary.loc['B','слов']} и {summary.loc['C','слов']}.")
negative = results[(results.тип=='без ответа') & (results.режим==best)]
print('На вопросах без ответа:', negative.статус.value_counts().to_dict())
print('Не удалось проверить или разобрать ответов:', (results.статус=='ошибка').sum())
display(results[(results.вопрос.isin(changed)) | ((results.режим==best) & (results['все источники']==0))])
for name, table in [('search',search),('context',comparison),('answers',results)]:
    table.to_csv(DATA/f'{name}.csv', index=False, encoding='utf-8-sig')
(DATA/'context.json').write_text(json.dumps({'mode':best}))
print('Сохранил таблицы и context.json в', DATA)
variants = {'A':'первые 3 чанка', 'B':'первые 3 без дублей', 'C':'без дублей с соседними чанками'}
pairs_ok = comparison[(comparison.тип=='составные') & (comparison.режим==best)].все.sum()
line = f"| Контекст | {variants[best]}. Все нужные чанки попали в контекст для {summary.loc[best,'все']} из {len(wide)} вопросов, для составных {pairs_ok} из {len(my_complex)} | №10 |"
print(line)
base_path = DATA/'Baseline.ipynb'
if base_path.exists():
    base = json.loads(base_path.read_text())
    intro = base['cells'][0]
    intro_text = ''.join(intro['source']).strip().splitlines()
    intro['source'] = chr(10).join([l for l in intro_text if not l.startswith('| Контекст |')] + [line])
    (DATA/'Baseline_final.ipynb').write_text(json.dumps(base, ensure_ascii=False, indent=1))
    print('Сохранил Baseline_final.ipynb')
""")
md("## Свой вопрос")
add("""
# result = ask('Что обязан сделать водитель при аварии с пострадавшими?', best)
# print(result['answer'], result['citations'])
""")
nb = dict(nbformat=4, nbformat_minor=5, cells=cells,
          metadata={'kernelspec':dict(name='python3', display_name='Python 3', language='python'),'accelerator':'GPU'})
(root/'notebooks'/'Занятие_10_повтор.ipynb').write_text(json.dumps(nb, ensure_ascii=False, indent=1))
