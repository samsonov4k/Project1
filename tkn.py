# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

# Модуль tkn - онсновной модуль проекта. Нормализация, токенизация, разметка при помощи PyMorhy3, коррекция разметки по словарю активных лексем

import re
from pymorphy3 import MorphAnalyzer
import lxm, txt

_cache = {} #глобальная переменная модуля, служит для кэширвоания микроправил по их имени с целью однокартного вычисления


MORPH = MorphAnalyzer() #глобальная переменная
LEXEMES = lxm.Lexemes() #глобальная переменная

#ПОРЯДОК В КОРТЕЖЕ
#Кортеж сделан для простоты и скорости. В будущем будет заменён на разметочный класс, как в модуле main2
Слово = Word = 0
НФ = Lemma = 1  
ЧР = POS = 2  
Падеж = Case = 3  
Число = Number = 4  
Род = Gender = 5  
Известен = IsKnown = 6  
Разметка = Parse = 7  


class Token:
    def __init__(self, string, sep='', use_dict=True):
        self.string = string
        self.s = string.lower()
        self.sep = sep
        self.len = len(string)
        self.parses = MORPH.parse(string) # разметка pymorphy. Переменная хранит список объектов класса Parse

        if self.s=='пастьера': #для отладки
            pass

        self.marks = None

        if use_dict:  #делаем разметку по активному словарю, только если есть флаг
            self.marks = LEXEMES.check(self) # разметка по активному словарю. Переменная хранит разметку (сейчас это датафрейм, то есть, "список строк")

        self.tags = get_tags(self) # синтетичекая разметка pymorphy + коррекция. Хранится в виде списка кортежей
        self.poses = get_poses(self.tags) # спсиок частей речи
        self.comment =''
        self.mark ='' #для разметки токенов
        self.stem ='' #для разметки токенов. Это основа слова, но она зависит от части речи
        self.ending ='' #для разметки токенов. Это окончание, оно зависит от части речи
        self.temp_result =[]  #временный результат анализа

    def __repr__(self):
        """Вызывается в интерактивной оболочке и repr(token)"""
        cls_name = self.__class__.__name__
        return f'{cls_name}{self.__str__()})'

    def __str__(self):
        """Вызывается при print(token)"""
        return f"({self.string}, {self.tags})"


# класс служит для разметки фразы
class Phrase:
    def __init__(self, token0, token1, tag):
        self.tokens=[]
        self.tokens.append(token0)
        self.tokens.append(token1)
        self.tag = tag
        self.string = ''
        
        


def get_poses(tags):
    l = [tag[ЧР] for tag in tags ]
    return set(l)


def get_adj_stop_list():
    rule_name = 'adj_stop_list'

     #кэширование
    if rule_name in _cache:
        return _cache[rule_name]  # Возвращается значение
    #кэширование

    l= 'который некоторый этот тот весь такой какой другой каждый всякий любой сам многий свой его её их сей сих наш мой '.split()
    res = []
    
    for word in l:
        stem = lxm.get_stem_adj(word)
        res.append(stem)

    #кэширование
    _cache[rule_name] = res
    #кэширование

    return res




def get_tags(token, paramPOS=""):
    #получим список кортежей:
    # исходное слово,
    # начальная форма
    # часть речи
    # падеж
    # число
    # род
    # известен
    # разметка     

    res = []
    #ПРИОРИТЕТНО БЕРЁМ РАЗМЕТКУ ИЗ АКТИВНОГО СЛОВАРЯ
    if str(type(token.marks))== "<class 'pandas.core.frame.DataFrame'>" and len(token.marks)>0: #обязательно проверим, что переменная содержит датафрейм
        for index, m in token.marks.iterrows():
            # Добавляем кортеж в результат
            res.append((
                token.s,      # Исходное слово
                m['word'],    # Нормальная форма
                m['POS'],     # p.tag.POS Часть речи
                '',       # Падеж
                '',       # Число
                m['gender'],     # Род
                False,       # Словарное слово
                None                 # объект Parse
            ))            
 #       print('!!!'+token.s)
        return res

    #В ПРОТИВНОМ СЛУЧАЕ БЕРЁМ РАЗМЕТКУ СТАНДАРТНОГО ПАРСЕРА
    for p in token.parses:
        # Проверяем, что POS не None
        if p.tag.POS is None:
            continue

        POS = p.tag.POS
        if POS == 'PRTF':
            POS = 'ADJF'  # для целей данного исследования причастия - это прилагательные
            
        # Проверяем часть речи (только если POS задан)
        if paramPOS != "" and  POS != paramPOS:
            continue

                
        if POS=="NOUN" and len(p.word)<2 or \
           POS=="ADJF" and len(p.word)<2: #Существительные и прилагательные должны быть длинее 2 символов
            continue
        

        if p.tag.POS=="ADJF" and lxm.get_stem_adj(p.normal_form) in get_adj_stop_list():
            continue 
        
        
        # Добавляем кортеж в результат
        res.append((
            p.word,           # Исходное слово
            p.normal_form,    # Нормальная форма
            POS,              # p.tag.POS Часть речи
            str(p.tag.case),       # Падеж
            str(p.tag.number),     # Число
            str(p.tag.gender),     # Род
            p.is_known,       # Словарное слово
            p                 # Сам объект Parse
        ))    

    # res = [(mark.word, mark.normal_form, mark.tag.POS, mark.tag.case, 
    #     mark.tag.number, mark.tag.gender, mark.is_known, str(mark.tag), mark) 
    #     for mark in parses if (mark.tag.POS is not None) 
    #     and ((POS=="") or (mark.tag.POS==POS) ) #Проверяем часть речи, но только, еслионо задано

    #     and ((mark.tag.POS!="NOUN") or (len(mark.word))>1) #Существительные должны быть длиннее 1 символа
    #     and ((mark.tag.POS!="ADJF") or (len(mark.word))>2) #Прилагательные должны быть длинее 2 символов
    #     and ((mark.tag.POS!="ADJF") or not mark.normal_form in 'который этот тот весь такой'.split() ) 
        
    #     ]  
    
    # Удаляем дубликаты
    res = list(dict.fromkeys(res))    
    
    return res


def normalize_text(text, no_comment=False):
    # 1. Пробелы: множественные меняем на один один, убираем неправильные пробелы
    text = text.replace('\t', ' ').replace(' ', ' ') #здесь табуляция и неправильный пробел

    text = text.replace("́","") # Убираем символ ударения

    
    while '  ' in text:
        text = text.replace('  ', ' ')

    text = text.replace('\n ', '\n').replace(' \n', '\n')
    
    # 2. Больше двух переводов строки меняем на два перевода
    text = text.replace('\n\n\n', '\n\n').replace('\n\n\n', '\n\n')
    while '\n\n\n' in text:
        text = text.replace('\n\n\n', '\n\n')
    
    # 3. Знаки препинания подтягиваем к словам
    punctuation = '.,!?;:'
    for sign in punctuation:
        text = text.replace(' ' + sign, sign)
#        text = text.replace(sign + ' ', sign)
    
    #удаляем всё в квадратных скобках
    text = re.sub(r'\[[^\]]*\]', '', text)
    # \[       # [
    # [^\]]*   # любой символ кроме ], 0+ раз (нежадно)
    # \]       # ]    


    # Исключаем строки, начинающиеся с "//"
    if no_comment:
        lines = []
        for line in text.split('\n'):
            stripped = line.strip()
            if not stripped.startswith('//'):
                lines.append(line)
        text = '\n'.join(lines)
    
    return text


#Функция токенизирует текст по такому принципу
# - тоекны бются по пробельным разделителям, эти разделители сохраняются
# - знак пунктуации всегда в отдельном токене. 
def tokenize(text, use_dict=True):
    '''Функция токенизирует текст, рзбивая его на токены по пробельным символам. Знаки пункутации становятся отдельным токеном. 
    Информация о пробельном разделителе сохраняется с целью иметь возможность собрать текст обратно'''

    # Функция только токенизирует текст, нормализаци яделается отдельно

    # Шаг 1: разобъём текст предварительно по пробельным разделителям

     # Паттерн: слово и пробел
    pattern = r'([^\s]+)([\s]*)'  
    #([^\s]+)  - непробелные символы
    #([\s]) - пробельные символы

    base_tokens = re.findall(pattern, text)  # кортежи (слово, разделитель)
    
    # Шаг 2: Обработка каждого кортежа, разобъём символами пунктации, пробельный разделитель прибавим к последней подстроке
    # этот шаг делаем уже после деления по пробельным символам с целью сохранить информацию о пробельном символе
    punctuation = r'.,"№;%:?!*()[]{}@$#^&\'«»/\+'

    tokens = []    
    for token, space in base_tokens:
        substrings = txt.split_by_seps(token, punctuation)
        l = len(substrings)


        for i in range(l-1): 
            tokens.append( (substrings[i], '')) # добавляем все подстроки с пустым разделителем

        tokens.append((substrings[l-1], space)) # добавляем последюю подстроку с разделителем


    #return tokens # возвращаем список токенов-кортежей

    # шаг 3. (наша специфика). Токены у нас - это не массив кортежей, а массив объектов Token
    return [Token(string, sep, use_dict) for string, sep in tokens] #возвращаем список токенов-объектов


def tokens2text(tokens):
    '''собиаем текст обратно. Если mark задано, то используем mark вмеcто string'''
    
    text = ''
    for token in tokens:
        if token.mark:
            text+=token.mark+token.sep
        else:
            text+=token.string+token.sep

    return text


def phrase_str(tag1, tag2):

    # мы должны получить фразу в начальной форме, но пока у нас начальная форма прилагательного и существительного
    # их нуэно согласовать для удобочитаемости
    # поэтому, если второй токен - существительное женского или среднего рода, ставим первый токен в этот род
    gender = tag2[Gender]
    if gender in ['femn','neut'] or tag1[Parse]!=None and tag1[Parse].tag.POS=='PRTF' and gender=='masc': 
    #если род женский или средний, а для причастия даже мужской,т.к. лемма причастия - инфинитив

        form = tag1[Parse].inflect({'nomn', 'sing', f'{gender}'})
        if form:
            w=form.word
        else:
            w = "?"+tag1[НФ]
    else:
        w = tag1[НФ]
        
    s = w+" "+tag2[НФ]

    return s
    
# РАЗДЕЛ "ФРАЗЫ". ФУНКЦИИ ДЛЯ РАБОТЫ С СОГЛАСОВАНИЕМ

#Функция выводит кандидатов на ошибку разбора
def make_candidate(token0, token1, comment):

    if comment =='': # если строка пустая, то комментирвоать не нужно
        return 
    tags0 = get_tags(token0, 'ADJF')
    tags1 = get_tags(token1, 'NOUN')

    _0 = tags0[0]
    _1 = tags1[0]

    if not _0[IsKnown] or not _1[IsKnown]:
        _0add=''
        if not _0[IsKnown]:
            _0add='?'

        _1add=''
        if not _1[IsKnown]:
            _1add='?'+str(_1[Gender])
        
        print(f'Не найдено согласование {token0.string} {token1.string} ({_0[НФ]+_0add} {_1[НФ]+_1add}) {comment}')


def concord(token0, token1, type='AN', comment=''):
    '''Функция согласовывает токены, возвращая массив вариантов разметки в списке объектов Phrase'''
    res = []  
    strings = [] 
    #согласование прилагательного с существительным
    if type == 'AN':
        tags0 = get_tags(token0, 'ADJF')
        tags1 = get_tags(token1, 'NOUN')

        for _0 in tags0:
            for _1 in tags1:

                skip = _0[Parse] ==None or _1[Parse]==None  # если слово размечено не через pymorphy3, пропускаем часть проверок

                if (_0[Число]==_1[Число] or skip) and (_0[Падеж]==_1[Падеж] or skip) and _0[Число]=='plur' or \
                   (_0[Число]==_1[Число] or skip) and (_0[Падеж]==_1[Падеж] or skip) and _0[Число]=='sing' and _0[Род]==_1[Род]:

                    strings.append( phrase_str(_0,_1))
                    res.append(Phrase(token0, token1, _1)) # Добавляем фразу в результат, разметку берём второго слова
        # # Удаляем дубликаты
        strings = list(set(strings))


        if len(strings)==0:
            make_candidate(token0, token1, comment)  # выводим кандидатов
 


   
    elif type == 'NN':
        tags0 = get_tags(token0, 'NOUN')
        tags1 = get_tags(token1, 'NOUN')
        for _0 in tags0:
            for _1 in tags1:
                if _1[Падеж]=='accs':
                    res.append(Phrase(token0, token1, _1)) # Добавляем фразу в результат, разметку берём второго слова
#        token1.comment = make_comment(res, 'матем') # забиваем найденную лексему, если она одна, в комментарий к второму токену
        # # Удаляем дубликаты
        # res = list(dict.fromkeys(res))  


    string = token0.string+token0.sep+ token1.string

    if len(strings)>0:
        if strings[0]==string.lower():
            #токены совпадают с начальной формой, в разметку ставим только квадратные скобки
            token0.mark = "["+token0.string
            token1.mark = token1.string+']'
        else:#токены не совпадают с начальной формой, в разметку ставим сначала полученную строку
            token0.mark = "["+token0.string
            token1.mark = token1.string+' ('+strings[0]+')]'

 


    return res
    
    
def print_phrase(phrase):
    t = ''
    for token in phrase.tokens:
        t+=token.s+' '

    is_known_str=""
    if not phrase.tag[IsKnown]:
        is_known_str="=несловарн."        
    print(t+"="+str(phrase.tag[:IsKnown])+ is_known_str)
    
#                print(*tup[:6])


def make_phrases(tokens, comment):

#    for i in range(100):


    skip_one=False
    for i in range(len(tokens)-1):
        if skip_one:
            skip_one=False
            continue

        token0 = tokens[i]
        token1 = tokens[i+1]

        if token0.s== 'любимым':
            pass

        #ADJF - полные прилагательные
        #ADJS - краткие прилагательные (краткие не берём)
        if 'ADJF' in token0.poses and 'NOUN' in token1.poses: 
            if txt.starts_by_num(token0.s): #по условию задачи пропускаем прилгательные, начинающиеся с цифры
                continue

            c = concord(token0, token1, 'AN', comment)  
            if len(c)>0:
                skip_one = True #отступаем один токен вперёд
                continue

        # if 'NOUN' in token0.poses and 'NOUN' in token1.poses: 
        #     c = coordinate(token0, token1, 'NN')
            # for phrase in c:
            #     print_phrase(phrase)
    
  #      print(pos_set(p))
        a=1

