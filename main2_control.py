# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

# Модуль main2_control предназначен для контрольной разметки тремя альтернативными способами

import stanza, spacy, glob, os
import txt, tkn, lxm
from pymystem3 import Mystem


#ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ МОДУЛЯ. ЗАГРУЖАЕМ АНАЛИЗАТОРЫ

try:
    STANZA = stanza.Pipeline('ru', download_method=None, logging_level='ERROR')
    #print("Модель ru уже скачана")
except Exception as e:
    if "model not found" in str(e).lower() or "download" in str(e).lower():
        print("Скачиваем модель ru...")
        stanza.download("ru")
        STANZA = stanza.Pipeline('ru')
    else:
        raise
    
SPACY = spacy.load("ru_core_news_md")

MYSTEM = Mystem()

#КЛАССЫ МОДУЛЯ

class Tag:
    """Класс предназначен для работы с разметкой токенов"""
    def __init__(self, lemma:str, pos:str, src, feats={}):
        self.lemma = lemma  #строка
        self.pos = pos #строка
        self.src = src #источник данных, зависит от типа парсера
        self.feats = feats  #словарь

        self.pos2 = pos # в эту строку мы положим модифицированную часть речи, чтобы разобраться с причастиями stanza и другими подобными проблемами
    
    def __str__(self):
        return f"({self.lemma}, {self.pos}, {self.feats})"
    
    def __repr__(self):
        cls_name = self.__class__.__name__
        return f"{cls_name}{self.__str__()}"
    
    def get(self, feat, default=''):
        """Безопасно возвращает значение из self.feats"""
        return self.feats.get(feat, default)    
    


class TokenFrom:
    """Базовый класс для токенов из разных источников"""
    
    def __init__(self, word, string):
        self.string = string
        self.s = string.strip().lower()
        self.len = len(self.s)
        self.sep = ' '
        self.mark = ''
        self.tags = []  #список объектов типа Tag

        self.word = word  # сохраняем оригинальный объект

    @property
    def feats(self):
        """Виртуальное поле: возвращает token.tag.feats"""
        if len(self.tags)==0:
            {}
        else:
            return self.tags[0].feats

    @property
    def tag(self):
        """Виртуальное поле: возвращает token.tags[0]"""
        if len(self.tags)==0:
            None
        else:
            return self.tags[0]

    @property
    def lemma(self):
        """Виртуальное поле: возвращает token.tag.lemma"""
        if len(self.tags)==0:
            return ''
        else:
            return self.tags[0].lemma
    
    @property
    def pos(self):
        """Виртуальное поле: возвращает token.tag.pos"""
        if len(self.tags)==0:
            return ''
        else:
            return self.tags[0].pos
    @property
    def poses(self):
        """Виртуальное поле: возвращает token.get_poses()"""
        return self.get_poses()
    
    @property
    def poses2(self):
        """Виртуальное поле: возвращает token.get_poses2()"""
        return self.get_poses2()    

    def __repr__(self):
        """Вызывается в интерактивной оболочке и repr(token)"""
        cls_name = self.__class__.__name__
        return f'{cls_name}{self.__str__()})'

    def __str__(self):
        """Вызывается при print(token)"""
        return f"({self.string}, {self.tag})"

    def get(self, feat, default=''):
        """Безопасно возвращает значение из self.feats"""
        return self.feats.get(feat, default)
    
    def tell(self):
        """Метод 'рассказывает' о токене"""
        return f'{self.lemma}="{','.join(self.feats.values())}"'


    def get_tags(self, pos=''):
        """возвращает список тегов с отбором по части речи"""
        if pos == '':
            return self.tags
        return [tag for tag in self.tags if tag.pos == pos]
    
    def get_tags2(self, pos2=''):
        """возвращает список тегов с отбором по части речи из pos2"""
        if pos2 == '':
            return self.tags
        return [tag for tag in self.tags if tag.pos2 == pos2]    
    

    def get_poses(self):
        """возвращает список частей речи"""
        return list(set([tag.pos for tag in self.tags]))

    def get_poses2(self):
        """возвращает список модифицированных частей речи"""
        return list(set([tag.pos2 for tag in self.tags]))
        

class TokenFromStanza(TokenFrom):
    def __init__(self, word):
        super().__init__(word, word.text)

        feats = txt.get_feats(word.feats)
        self.tags.append(Tag(word.lemma, word.pos, word, feats))
        

    
class TokenFromSpacy(TokenFrom):
    def __init__(self, word):

        super().__init__(word, word.text)

        feats = txt.get_feats(str(word.morph)) #пока так, через строку 

        self.tags.append(Tag(word.lemma_, word.pos_, word, feats))

        self.sep = word.whitespace_



class TokenFromMyStem(TokenFrom):
    def __init__(self, word):

        # if 'analysis' in token and token['analysis']:
        #     word = token['text'].strip()
        #     lemma = token['analysis'][0]['lex']
        #     gr = token['analysis'][0]['gr']
        #     print(f"{word}: лемма='{lemma}', грамматика='{gr}'")

        old_string = word['text']
        super().__init__(word, old_string.rstrip())


        if self.s=='ужасный':
            pass

        sep_len = len(old_string) - len(self.string)

        if sep_len==0:
            self.sep = ''
        else:    
            self.sep = old_string[-sep_len:]

        self.ms_tags = []

        if 'analysis' in word and word['analysis']:
            for el in word['analysis']:
                gr =  el.get('gr')

                feats_list = txt.gr2feats_list(gr)

                for feats, src in feats_list:
                    tag = Tag(el.get('lex'), feats.get('pos'), src, feats)

                    #модифицируем pos2
                    if tag.pos == 'V' and 'прич' in src:
                        tag.pos2='PART'

                    self.tags.append(tag)


#ФУНКЦИИ МОУДУЛЯ



# def get_new_file_name(file_name, param_dir='stanza/'):
#     '''Функция возвращает новое имя файла с учётом подкаталога'''
    
#     file_name = file_name.replace('\\','/')
#     n = file_name.rfind("/");
#     if n==-1:
#         new_dir = param_dir
#         new_file_name = new_dir+file_name
#     else:
#         new_dir = file_name[0:n+1] + param_dir

#         new_file_name = new_dir +file_name[n+1:]

#     if not os.path.exists(new_dir):
#         os.mkdir(new_dir)
        
#     return new_file_name



def phrase_str(t0, t1, full=False):

    if full:
        if t0.get("number")=='plur' or t1.get("number")=='plur':
            #для множественного числа не показхываем род
            s= f'{t0.lemma}={t0.get("case", '·')}={t0.get("number", '·')} {t1.lemma}={t1.get("case", '·')}={t1.get("number", '·')}'
        else:
            s= f'{t0.lemma}={t0.get("case", '·')}={t0.get("gender", '·')}={t0.get("number", '·')} {t1.lemma}={t1.get("case", '·')}={t1.get("gender", '·')}={t1.get("number", '·')}'
    else:
        s= f'{t1.lemma}'.lower()

    return s
    



def parse_text_stanza(text):
    doc = STANZA(text)

    #Реультат Станза преобразуем в массив массивов наших токенов для обработки
    lines = []
    for sent in doc.sentences:
        line = []
        for word in sent.words:
            line.append( TokenFromStanza(word))

        lines.append(line)

    #Обработаем результат
    for line in lines:
        for i in range(len(line)-1):
            t0=line[i]
            t1=line[i+1]
            if t0.s in 'обжаренную образовавшемся'.split():
                pass

            if t1.s=='бармаглот' or t1.s=='брандашмыг':
                pass  # для отладки

            if (t0.pos == 'ADJ' or t0.pos== 'VERB' and t0.get('verbform') == 'part') and (t1.pos == 'NOUN' or t1.pos == 'PROPN'):

                if t0.get('variant')=='short':
                    continue  #краткое прилагательное пропускаем по условию задачи
                if txt.starts_by_num(t0.s):
                    continue  #запрещаем начинающиеся с цифры

                if lxm.get_stem_adj(t0.lemma) in tkn.get_adj_stop_list():
                    continue  #это прилагательные с омонимией в основном с местоимением. Исключаем для совместимости результатов

                #здесь проверим согласование
                #По падежу проверим только если для t0 падеж дан (особенность stanza для прилагательных не всегда даёт падеж)

                # if t0.get('number')==t1.get('number') and (t0.get('case')==t1.get('case') or not t0.get('case')) and t0.get('number')=='plur' or \
                #    t0.get('number')==t1.get('number') and (t0.get('case')==t1.get('case') or not t0.get('case')) and t0.get('number')=='sing' and t0.get('gender')==t1.get('gender'):
                if t0.word.head == t1.word.id:
                    #Согласовано
                    ph = phrase_str(t0, t1)
                    s = t1.s # это в нижнем регистре и берём только второй токен, так как первый может быть не согасован по роду с леммой второго токена
                    add_str = ''
                    if ph!=s: # запишем лемму второго токена в скобках только если она отличается от второго токена как такового
                        add_str = f" ({ph})"

                    t0.mark = '['+t0.string
                    t1.mark = t1.string + add_str + ']'

                    i+=1# отступим вперёд
                    #print(t0, t1)
                else:
                    #Проверка на согласование не пройдена
                    #запишем во второй токен разметку, но не будем отступать, возможно на следующем шаге она затрётся при проверке
                    t1.mark = t1.string +  f' [({t0.lemma}="{','.join(t0.feats.values())}" {t1.lemma}="{','.join(t1.feats.values())}")]'

                    # фраpазу мы положили в квадратных и круглых скобках не взяв в квадратные скобки исходное выражение
                    # поскольку для разметки stanza мы будем игнорировать то, что в круглых скобках 
                    # (т.к. там лемма прилагательного не согласованна с леммой существительного), поэтому такая разметка в квадратных и сразу 
                    # в круглых будет проигнорирвоана при сопоставлении результатов

#                    print(t0, t1)


    #Сформируем текст и запишем  его

    text=''
    for line in lines:
        for token in line:
            if token.mark:
                text += token.mark + " "
            else:
                text += token.string + " "
        text+='\n'

    text = txt.glue_punct(text) #Прилепляем пунктуацию к словам. Это нужно для stanza так как она не помнит разделители

    return text



def parse_text_spacy(text):
    doc = SPACY(text)


    # 
    # Создаём наши токены
    tokens = []
    for word in doc:
        # if word.text.strip()=='':
        #     continue

        tokens.append(TokenFromSpacy(word))

    #Обрабатываем
    for i in range(len(tokens)-1):
        t0=tokens[i]
        t1=tokens[i+1]
        if t1.s == 'бармаглот':
            pass
        if t0.s in 'обжаренную образовавшемся бойся'.split():
            pass

        #spacy очень часто помечает причастия, как прилагательные, однако причастия тоже нужно специально взять
        if (t0.pos == 'ADJ' or t0.pos== 'VERB' and t0.get('verbform') == 'part') and (t1.pos == 'NOUN' or t1.pos == 'PROPN') :  #Для 
            
            if t0.get('stylevariant')=='short':
                continue  #краткое прилагательное пропускаем по условию задачи
            if txt.starts_by_num(t0.s):
                continue  #запрещаем начинающиеся с цифры


            if lxm.get_stem_adj(t0.lemma) in tkn.get_adj_stop_list():
                continue  #это прилагательные с омонимией в основном с местоимением. Исключаем для совместимости результатов


            #проверим согласование
            if t0.word.head == t1.word:  # данная группа согласована по мнению spacy

                #Напишем лемму существительного в скобках, если она отличается    
                if t1.lemma==t1.s:
                    add_str = ''
                else:    
                    add_str = f' ({t1.lemma})'
                
                tell_str=f' {{{t0.tell()} {t1.tell()}}}'  # данная строка рассказывает нам в фигурных скобках грамматику токенов

                t0.mark = '['+t0.string
                t1.mark = t1.string + add_str +tell_str+ ']'

                i+=1# отступим вперёд
                
            else:
                # не согласовано. Расскажем это во втором токене
                t1.mark = t1.string + f' [({t0.tell()} {t1.tell()})]'


    

    #Собираем обратно
    text=''
    for token in tokens:
        if token.mark:
            text += token.mark + token.sep
        else:
            text += token.string + token.sep

#    text = finish_text(text)

    return text


def concord_mystem(t0, t1, type):

    if type == 'AS':
        tags0=t0.get_tags('A')+t0.get_tags2('PART') #причастия тоже сюда включаем
        tags1=t1.get_tags('S')

        for _0 in tags0:
            if 'кр' in _0.src:
                continue  # по условию пропускаем краткие прилагательные

            for _1 in tags1:            
                if _0.get('number')==_1.get('number') and _0.get('case')==_1.get('case') and _0.get('number')=='мн' or \
                    _0.get('number')==_1.get('number') and _0.get('case')==_1.get('case') and _0.get('number')=='ед' and _0.get('gender')==_1.get('gender'):

                    #Согласовано
                                        
                    #Напишем лемму существительного в скобках, если она отличается    
                    if _1.lemma==t1.s:
                        add_str = ''
                    else:    
                        add_str = f' ({_1.lemma})'

                    t0.mark = '['+t0.string
                    t1.mark = t1.string + add_str + ']'

                    return True
                # не согласовано. Расскажем это во втором токене
                t1.mark = t1.string + f' [({_0.lemma}="{_0.src}" {_1.lemma}="{_1.src}")]' 
                # фактически мы сюда пишем информацию о последней несогласованной паре
                # но зато, если сработает проверка на краткое прилагательное выше, то мы вообще не получим скобочек, а это правильно
        

    return False




def parse_text_mystem(text):

    #print(''.join(m.lemmatize("Красивая мама красиво мыла раму")))    
    doc = MYSTEM.analyze(text)

    tokens=[]
    for word in doc:
        string = word['text']
        if string.strip()=='' and len(tokens)>0: # это токен mystem c одними разделителями и он не первый
            #добавим информацию о пробельных символах к разделителю предыдущего токена
            tokens[len(tokens)-1].sep+=string
        else:
            #создадим наш токен
            tokens.append(TokenFromMyStem(word))

    #Обрабатываем
    skip_one = False
    for i in range(len(tokens)-1):
        if skip_one:
            skip_one=False
            continue

        t0=tokens[i]
        t1=tokens[i+1]
        # if t1.s == 'брандашмыг':
        #     print(t1)
        #     pass

        if t0.s == 'запечатанных':
            pass


        if ('A' in t0.poses2 or 'PART' in t0.poses2) and 'S' in t1.poses: # PART - это модифицированная часть речи. Её нет в стандартном MyStem. Мы её вводим, поэтому смотрим poses2
            if concord_mystem(t0, t1, 'AS'): # функция ищет согласование и оставляет о нём сведения в поле mark токена
                skip_one = True  # пропускаем одну следующую строчку


    #Собираем обратно
    text=''
    for token in tokens:
        if token.mark:
            text += token.mark + token.sep
        else:
            text += token.string+ token.sep

    return text
    



def make_text(file_name):

    print(file_name)

    #Шаг 1 Анализ
    text = txt.read_text(file_name)
    text = tkn.normalize_text(text)


    new_text = parse_text_stanza(text)
    txt.write_text(new_text, txt.get_new_file_name(file_name, 'stanza/'))

    new_text = parse_text_spacy(text)
    txt.write_text(new_text, txt.get_new_file_name(file_name, 'spacy/'))

    new_text = parse_text_mystem(text)
    txt.write_text(new_text, txt.get_new_file_name(file_name, 'mystem/'))



def make_texts(path):
    files = glob.glob(path)
    for file_name in files:
        make_text(file_name)
        #break




make_texts(r'texts/*.md')
# make_texts(r'texts/_варкалось.md')
#make_texts(r'texts/Пастьера.md')
# make_texts(r'texts/Конфи.md')
# make_texts(r'texts/Клафути.md')
# make_texts(r'texts/Муджадара.md')
# make_texts(r'texts/Куриный паприкаш.md')
# make_texts(r'texts/Маллиган стью.md')



