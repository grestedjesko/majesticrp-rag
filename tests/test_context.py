import unittest
from unittest.mock import patch

from backend import rag

def chunk(i, text, section='I'):
    return {'chunk_id': f'law::{i}', 'source':'law', 'text':text, 'section':section}

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.rows = [chunk(0,'first'), chunk(1,'next'), chunk(2,'first'),
                     chunk(3,'second','II'), chunk(4,'third','III')]
        ctx = patch.object(rag, 'my_by_id', {r['chunk_id']:r for r in self.rows}, create=True)
        ctx.start()
        self.addCleanup(ctx.stop)
        self.hits = [self.rows[i] for i in [0,2,3,4]]

    def test_duplicates(self):
        a = rag.make_context(self.hits, 'A')
        b = rag.make_context(self.hits, 'B')
        self.assertEqual(list(a['origins']), ['law::0','law::2','law::3'])
        self.assertEqual(list(b['origins']), ['law::0','law::3','law::4'])
        self.assertEqual(b['removed'], ['law::2'])

    def test_neighbor_and_section(self):
        c = rag.make_context(self.hits[:3], 'C')
        self.assertEqual(c['origins'], {'law::0':'поиск','law::1':'сосед','law::3':'поиск'})

    def test_citation_outside_budget(self):
        budget = rag.words(self.hits[:1])
        c = rag.make_context(self.hits, 'C', budget)
        self.assertEqual(c['used'], budget)
        self.assertIn('law::1', c['dropped'])
        bad = rag.GroundedAnswer(answer='x', sufficient_evidence=True, cited_chunk_ids=['law::1'])
        with patch.object(rag, 'call_structured', return_value=(bad, {'status':'validated'})):
            _, ids, meta = rag.generate_answer('question', c)
            self.assertFalse(meta['valid'])
            self.assertEqual(ids, [])

    def test_no_evidence(self):
        with patch.object(rag, 'call_structured') as model:
            _, ids, meta = rag.generate_answer('q', rag.make_context([], 'B'))
            model.assert_not_called()
            self.assertFalse(ids)
            self.assertEqual(meta['status'], 'empty')

class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(chunk(0, 'first'), score=.8), dict(chunk(1, 'second'), score=.4)]
        dense = patch.object(rag, 'my_dense_search', return_value=self.rows)
        self.dense = dense.start()
        self.addCleanup(dense.stop)

    def test_threshold_without_article_reference(self):
        self.dense.return_value = [dict(self.rows[0], score=.2823)]
        with patch.object(rag, 'generate_local', side_effect=AssertionError):
            for q in ['штраф 40', 'Что такое NLR?', 'что такое дм?', 'Какой промокод действует сегодня?']:
                hits, trace = rag.retrieve(q)
                self.assertFalse(hits)
                self.assertEqual(trace['route'], 'порог')

    def test_numbers_and_latin_use_hybrid(self):
        with patch.object(rag, 'my_bm25_search', return_value=self.rows) as bm25, patch.object(
                rag, 'rerank', return_value=self.rows) as rerank:
            for q in ['скорость 70 км/ч', 'штраф 40', 'Что такое NLR?']:
                _, trace = rag.retrieve(q)
                self.assertEqual(trace['route'], 'Hybrid + rerank')
                bm25.assert_called_with(q)
                self.assertEqual(rerank.call_args.args[0], q)

    def test_hyde_even_with_high_score(self):
        with patch.object(rag, 'llm_hypothetical_passage', return_value=('текст правил', {})) as hyde:
            for q in ['что такое дм?', 'где парковаться?']:
                _, trace = rag.retrieve(q)
                self.assertEqual(trace['route'], 'HyDE')
                hyde.assert_called_with(q)
                self.dense.assert_called_with('текст правил', prefix='search_document: ')

    def test_unsplit_question_tries_hyde_then_falls_back(self):
        q = 'где и как парковаться?'
        with patch.object(rag, 'llm_decompose', return_value=([q], {})), patch.object(
                rag, 'llm_hypothetical_passage', return_value=('', {})) as hyde:
            hits, trace = rag.retrieve(q)
            hyde.assert_called_once_with(q)
            self.assertEqual(trace['route'], 'FRIDA')
            self.assertEqual(hits, self.rows)

    def test_decomposition(self):
        subs = ['парковка', 'остановка']
        with patch.object(rag, 'llm_decompose', return_value=(subs, {})), patch.object(
                rag, 'dense_batch', return_value=[self.rows, self.rows]) as batch:
            hits, trace = rag.retrieve('парковка и остановка')
            batch.assert_called_once_with(subs, 3)
            self.assertEqual(trace['route'], 'Decomposition')
            self.assertEqual(hits[0]['found_for'], subs)

class ArticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        from pathlib import Path
        rows = json.loads((Path(rag.__file__).resolve().parents[1] / "data" / 'final_chunks.json').read_text())
        cls.index = rag.build_article_index(rows)

    def setUp(self):
        index = patch.object(rag, 'article_index', self.index, create=True)
        index.start()
        self.addCleanup(index.stop)

    def test_all_articles(self):
        from collections import Counter
        self.assertEqual(Counter(code for code, _ in self.index),
                         {'УК':159, 'ДК':66, 'ПК':81, 'КоАП':81, 'НК':32, 'ГК':38, 'ТК':33, 'ЭК':31})
        for (code, number), rows in self.index.items():
            for title in [code, rows[0]['title']]:
                hits, trace = rag.retrieve(f'статья {number} {title}')
                self.assertNotIn('score', trace)
                ctx = rag.make_context(hits, 'C')
                self.assertEqual(list(ctx['origins']), [r['chunk_id'] for r in rows])
                self.assertTrue(rows[0]['text'].splitlines()[1].lower().startswith('статья '+number))
                self.assertEqual(ctx['dropped'], [])

    def test_duplicate_and_long_articles(self):
        hits, _ = rag.retrieve('ст. 4,2 НК')
        self.assertEqual(len(hits), 2)
        self.assertIn('Налогоплательщик', hits[0]['text'])
        self.assertIn('Министерство Финансов', hits[1]['text'])
        hits, _ = rag.retrieve('статья 19.1 процессуального кодекса')
        self.assertEqual(len(rag.make_context(hits, 'C')['selected']), 12)

    def test_reference_formats(self):
        for q in ['что по 7.1 ук', 'ст.7.1 УК', 'УК 7.1', '7.1 статья уголовного кодекса',
                  'УК 7.1 что это?', 'УК 7,1 что это?']:
            hits, _ = rag.retrieve(q)
            self.assertEqual(hits[0]['chunk_id'].split('::')[-1], '70')
        self.assertEqual(rag.article_reference('по 40 статье дорожного кодекса'), ('ДК', '40'))
        self.assertEqual(rag.article_reference('40-я статья ДК'), ('ДК', '40'))
        self.assertEqual(rag.article_reference('ст. 5 КоАП'), ('КоАП', '5'))
        self.assertFalse(rag.retrieve('статья 7.111 УК')[0])

    def test_ambiguous(self):
        for q in ['статья 40 Конституции', 'статья 10 закона о транспорте', 'что такое ТК?', 'за 3 нарушения по УК', '7.1 УК и ПК', '7.1 и 7.2 УК',
                  'мне 15 УК применяется?', 'по УК 3 нарушения']:
            self.assertIsNone(rag.article_reference(q))

    def test_informal_article(self):
        for q in ['меня вяжут за 10.7 что это?', 'Что по 10.7?', 'За что дают 10.7?',
                  'Меня задержали по 10,7, что будет?', '10.7', '10.7 УК', 'че там с 10.7 вообще', '10.7 мне прилетело', 'УК вроде 10,7']:
            hits, trace = rag.retrieve(q)
            self.assertEqual(trace['route'], 'Статья 10.7 УК')
            self.assertEqual(hits[0]['chunk_id'], self.index['УК','10.7'][0]['chunk_id'])
        self.assertEqual(rag.ask('что по 7.1?')['generation']['status'], 'clarification')
        for q in ['что по 10.7 и 7.1?', 'меня вяжут за 10']:
            self.assertIsNone(rag.article_reference(q))

    def test_inferred_code(self):
        q = 'Что за статья 10.7?'
        cid = self.index['УК','10.7'][0]['chunk_id']
        with patch.object(rag, 'generate_answer', return_value=('Текст', [cid], {})):
            result = rag.ask(q)
        self.assertTrue(result['answer'].startswith('Статья 10.7 УК'))
        self.assertEqual(list(result['context']['origins']), [cid])

    def test_clarify_or_decline_without_llm(self):
        with patch.object(rag, 'generate_answer', side_effect=AssertionError):
            result = rag.ask('статья 40')
            self.assertEqual(set(result['trace']['matches']), {'ДК', 'КоАП'})
            self.assertEqual(result['generation']['status'], 'clarification')
            self.assertIn('статья 40 ДК', result['answer'])
            self.assertIn('не найдена', rag.ask('статья 999')['answer'])
            self.assertIn('не найдена', rag.ask('статья 10.7 ДК')['answer'])
