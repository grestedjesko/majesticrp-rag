"""Проверка локальных маршрутов на размеченных вопросах без генерации."""
import os
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from backend import rag
from .questions import cases


class NeedsLLM(Exception):
    pass


def main():
    os.environ['HF_HUB_OFFLINE'] = '1'
    rag.setup(Path(__file__).resolve().parents[1] / "data")
    counts = Counter()
    routes = Counter()
    with patch.object(rag, 'generate_local', side_effect=NeedsLLM):
        for question, _, gold in cases(rag.my_by_id):
            try:
                found, trace = rag.retrieve(question)
            except NeedsLLM:
                counts['пропущено'] += 1
                print('Нужна LLM для поиска |', question)
                continue
            routes[trace['route']] += 1
            context = rag.make_context(found, 'C')
            ids = set(context['origins'])
            if gold:
                counts['проверено'] += 1
                hits = sum(bool(ids.intersection(options)) for options in gold)
                counts['полностью'] += int(hits == len(gold))
                status = f'{hits}/{len(gold)}'
            else:
                counts['без ответа'] += 1
                counts['пусто'] += int(not ids)
                status = 'есть кандидаты' if ids else 'пусто'
            print(trace['route'], '|', status, '|', question)
    print('Маршруты поиска', dict(routes))
    print('Все нужные источники в контексте', counts['полностью'], 'из', counts['проверено'])
    print('Пустой контекст на вопросах без ответа', counts['пусто'], 'из', counts['без ответа'])
    print('Пропущено вопросов с подготовкой через LLM', counts['пропущено'])


if __name__ == '__main__':
    main()
