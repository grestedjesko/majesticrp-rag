ROAD = 'new_york__dorozhnyy_kodeks_shtata_san_andreas.md::'
RULES = 'vse_servera__osnovnye_pravila_proekta.md::'
ZONES = 'vse_servera__pravila_igrovyh_zon.md::'
CRIMINAL = 'new_york__ugolovnyy_kodeks_shtata_san_andreas.md::'
WEAPONS = 'new_york__zakon_o_regulirovanii_oborota_oruzhiya_boepripasov_i_spetssredstv_v_sh.md::'
PROCESS = 'new_york__protsessualnyy_kodeks_shtata_san_andreas.md::'
WAR = 'vse_servera__pravila_voyny_za_territoriyu.md::'

my_eval = [
    {'question': 'что такое дб?', 'role': 'игрок', 'type': 'сокращение', 'gold_ids': [RULES + '39', RULES + '105'], 'evidence': 'DB (DriveBy'},
    {'question': 'какая статья за угон?', 'role': 'игрок', 'type': 'разговорный', 'gold_ids': [CRIMINAL + '89'], 'evidence': 'Неправомерное завладение'},
    {'question': 'какой лимит скорости при буксировке?', 'role': 'игрок', 'type': 'словоформа', 'gold_ids': [ROAD + '30'], 'evidence': 'не более 50 км/ч'},
    {'question': 'сколько можно гонять по городу?', 'role': 'игрок', 'type': 'разговорный', 'gold_ids': [ROAD + '29'], 'evidence': 'не более 100 км/ч'},
    {'question': 'что будет если занести деньги копу?', 'role': 'игрок', 'type': 'перефразировка', 'gold_ids': [CRIMINAL + '144'], 'evidence': 'Дача взятки должностному лицу'},
    {'question': 'что по 15.5 ук', 'role': 'госник', 'type': 'номер', 'gold_ids': [CRIMINAL + '144'], 'evidence': 'Статья 15.5.'},
    {'question': 'можно ли обыскать дом без ордера?', 'role': 'госник', 'type': 'перефразировка', 'gold_ids': [PROCESS + '5'], 'evidence': 'Неприкосновенность жилища'},
    {'question': 'сколько человек можно брать на капт?', 'role': 'краймовец', 'type': 'словоформа', 'gold_ids': [WAR + '6'], 'evidence': 'от 8 до 20'},
    {'question': 'можно ходить со стволом в руках?', 'role': 'игрок', 'type': 'разговорный', 'gold_ids': [WEAPONS + '43'], 'evidence': 'Открытое ношение огнестрельного оружия гражданским лицом запрещено'},
    {'question': 'что будет если убегать от полиции?', 'role': 'краймовец', 'type': 'разговорный', 'gold_ids': [CRIMINAL + '162'], 'evidence': 'Уклонение от расследования, задержания и суда'},
    {'question': 'статья 12.8 ук что это', 'role': 'госник', 'type': 'номер', 'gold_ids': [CRIMINAL + '112'], 'evidence': 'Статья 12.8.'},
    {'question': 'можно ли грабить в зеленой зоне?', 'role': 'краймовец', 'type': 'обычный', 'gold_ids': [ZONES + '0'], 'evidence': 'запрещены любые криминальные действия'},
    {'question': 'что такое дм?', 'role': 'новичок', 'type': 'сокращение', 'gold_ids': [RULES + '37'], 'evidence': 'DM (Deathmatch'},
    {'question': 'что такое мг?', 'role': 'новичок', 'type': 'сокращение', 'gold_ids': [RULES + '47'], 'evidence': 'MG (Meta Gaming)'},
    {'question': 'что такое нонрп?', 'role': 'новичок', 'type': 'сокращение', 'gold_ids': [RULES + '40'], 'evidence': 'NonRP'},
    {'question': 'можно ли выйти из игры когда меня вяжут?', 'role': 'новичок', 'type': 'разговорный', 'gold_ids': [RULES + '48'], 'evidence': 'выход из игры'},
    {'question': 'где можно парковаться?', 'role': 'игрок', 'type': 'обычный', 'gold_ids': [ROAD + '35'], 'evidence': 'Остановка и парковка разрешаются'},
    {'question': 'какая статья за наркотики?', 'role': 'краймовец', 'type': 'разговорный', 'gold_ids': [CRIMINAL + '123', CRIMINAL + '124', CRIMINAL + '125'], 'evidence': 'наркотических'},
    {'question': 'что будет если похитить человека?', 'role': 'краймовец', 'type': 'перефразировка', 'gold_ids': [CRIMINAL + '70'], 'evidence': 'Похищение человека'},
    {'question': 'что по 7.1 ук', 'role': 'госник', 'type': 'номер', 'gold_ids': [CRIMINAL + '70'], 'evidence': 'Статья 7.1.'},
]

my_complex = [
    {'question': 'сколько можно гонять по городу и что будет если убегать от полиции?', 'gold_ids': [ROAD + '29', CRIMINAL + '162']},
    {'question': 'можно ли грабить в зеленой зоне и сколько человек брать на капт?', 'gold_ids': [ZONES + '0', WAR + '6']},
    {'question': 'какая статья за угон и что будет если убегать от полиции?', 'gold_ids': [CRIMINAL + '89', CRIMINAL + '162']},
]

no_answer = [
    'Сколько стоит дом в Vinewood?',
    'Сколько платят на работе дальнобойщика?',
    'Где купить машину подешевле?',
    'Как прокачать навык стрельбы?',
    'Во сколько начинается ивент на сервере?',
]

# Все пары проверены по соседним фрагментам исходного документа.
pairs = [
    ('Что обязан сделать водитель при аварии с пострадавшими?', ROAD, 4, 'не трогаться', 'вызвать скорую'),
    ('Где идти пешеходу и что делать при приближении машины с сиреной и маячком?', ROAD, 16, 'по тротуару', 'воздержаться от перехода'),
    ('Какой лимит скорости в городе при обычной езде и при буксировке?', ROAD, 29, '100 км/ч', '50 км/ч'),
    ('С какой стороны парковаться и в сколько рядов можно ставить мотоциклы?', ROAD, 35, 'правой стороне', 'в два ряда'),
    ('Разрешена остановка у красного бордюра и на хайвее?', ROAD, 37, 'красному бордюру', 'чрезвычайной остановки'),
    ('Какой свет фар нужен ночью на освещённой улице в городе?', ROAD, 40, 'темное время суток', 'переключен на ближний'),
    ('Что считается NonRP Drive и какие есть послабления для внедорожников?', RULES, 40, 'вождение транспорта', 'внедорожного транспорта'),
]
for q, doc, i, first, second in pairs:
    my_complex.append(dict(question=q, gold_ids=[doc+str(i), doc+str(i+1)], evidence_pair=[first, second]))

for q, i, text in [('Что такое NLR?', 43, 'New Life Rule'), ('Что означает PG?', 44, 'Power gaming')]:
    my_eval.append(dict(question=q, role='новичок', type='сокращение', gold_ids=[RULES+str(i)], evidence=text))

no_answer.extend(['Какой промокод действует сегодня?', 'Сколько сейчас игроков онлайн на New York?',
                  'Когда выйдет следующее обновление лаунчера?'])

def cases(chunks):
    result = []
    for item in my_eval:
        assert all(item['evidence'] in chunks[c]['text'] for c in item['gold_ids'])
        # Любой из альтернативных источников закрывает один факт.
        result.append((item['question'], 'простые', [item['gold_ids']]))
    for item in my_complex:
        for cid, phrase in zip(item['gold_ids'], item.get('evidence_pair', [])):
            assert phrase in chunks[cid]['text']
        result.append((item['question'], 'составные', [[cid] for cid in item['gold_ids']]))
    return result + [(q, 'без ответа', []) for q in no_answer]
