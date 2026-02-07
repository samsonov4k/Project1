# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

# модуль Лексемы
# реализация концепции "активного словаря"
# если слово (лексема) добавлена в активный словарь, морфологический анализ будет работать по активному словарю приоритетно
# что даёт возможность корректировать морфологическую разметку pymorphy3 или другого морф-анализатора, 
# либо полностью её подменять, если на вход будет подан большой словарь

import txt, mrph
import pandas as pd

_cache = {} #глобальная переменная модуля, служит для кэширвоания микроправил по их имени с целью однокартного вычисления


class Lexeme:
    """Класс для представления лексемы."""
    
    def __init__(self, string: str, pos: str, gender: str = ""):
        self.string = string  # Исходная строка
        self.pos = pos        # Часть речи
        self.gender = gender  # Род (опционально)

class Mark:
    """Класс для представления разметки токена."""
    
    def __init__(self, string: str, pos: str, gender: str = ""):
        self.string = string  # Исходная строка
        self.pos = pos        # Часть речи
        self.gender = gender  # Род (опционально)


class Lexemes:
    """Класс для анализа текста по словарю лексем."""
    
    def __init__(self):

        self.project = make_project() # здесь загружаем данные 
        

    def check(self, token) -> list:
        """
        Анализирует токен и возвращает список объектов разметки.
        """


        marks = get_marks_noun(token, self.project)
        # if len(marks[0])>0:
        #     print(marks[0])

        return marks[0]




def make_endings(string):
    '''Функция готовит список окончаний - делит по пробелам, убирает дубли, сортирует по длине и алфавиту'''
    tokens = string.split()
    result = sorted(set(tokens), key=lambda x: (-len(x), x))
    return result

def load_adjs(project):
    text = txt.read_text('src/прилагательные.txt')

    text = text.replace("личной", "личный")#'это похоже на ошибку

    stop_list = "должен должон жив-здоров один-одинешенек стоп пик слабенек".split()# эти прилагательыне удаляем из словаря (имеет смысл дял словаря частотных слов)
    words = []
    for line in text.splitlines():
        word = line.strip()
        if word and not txt.ends_with_list(word, stop_list):
            word = word.lstrip('-')
            stem, ending =  txt.trim_end_list(word, project['ОкончанияПрилНФ'])
            words.append((word,stem, ending, 'ADJF', ''))

    df = pd.DataFrame(words, columns=['word', 'stem', 'ending', 'POS', 'gender'])
    df.set_index('stem')
    return df



def mr2pm(string):
    #функция переименовывает сущности в формат pymorphy3

    # в будущем можно сделать через словарь, который закешировать
    if string=='рм':
        return 'masc'
    elif string=='рж':
        return 'femn'
    elif string=='рс':
        return 'neut'
    else:
        return string

    
def get_param(vec, type):
    '''Функция достаёт из массива дополнительные характеристики, если они там содержатся, опираясь на значение type'''

    if len(vec)<=1:
        return ''
    
    if type == 'gender' or type == 'род':
        for v in vec[1:]:
            if v.startswith('р'):
                return v

    return ''       



def load_nouns(project):
    text = txt.read_text('src/существительные.txt')

    text = text.replace("плавсредства", "плавсредство")#'это похоже на ошибку

    stop_list = "ага безумная".split()# эти слова удаляем из словаря (для словаря частостных слов)

    words = []
    for line in text.splitlines():

        word = line.split('#')[0].strip().lower() #отрезаем комментарий
        if word and not txt.ends_with_list(word, stop_list):

            word_ = word.split('=')
            word = word_[0]

            stem, ending =  txt.trim_end_list(word, project['ОкончанияСущНФ'])
            gender = get_param(word_, 'gender')
            if not gender:
                gender = mrph.get_gender(stem, ending)


            words.append((word,stem, ending, 'NOUN', mr2pm(gender)))
    
            
    df = pd.DataFrame(words, columns=['word', 'stem', 'ending', 'POS', 'gender'])
    df.set_index('stem')#, inplace=True)

#    print(df)
    return df

def get_endings_adj():

    rule_name = "ОкончанияПрил"

    #кэширование
    if rule_name in _cache:
        return _cache[rule_name]  # Возвращается значение
    #кэширование


    adj_nf = "ий ый ой";
    adj = adj_nf+" ые ие ая ее ие ое ей ого его ых их ом ому ему ым им ем ыми ими ье ья ьи ьего ьей ьих ьим ьими ью ьею ую ию ею ою юю ею"#// о е а и ы ";
    
    result = make_endings(adj);

    #кэширование
    _cache[rule_name] = result
    #кэширование

    return result





def make_project():

    adj_nf = "ий ый ой";
    adj = adj_nf+" ые ие ая ее ие ое ей ого его ых их ом ому ему ым им ем ыми ими ье ья ьи ьего ьей ьих ьим ьими ью ьею ую ию ею ою юю ею"#// о е а и ы ";
	

    subj_nf = "ия ие ый ой ое е а о я е ь"
    subj = subj_nf+" ем ям еми ях ю и ий ию иям ии иями иях ой ою ам ах"

    #организм
    subj = subj+" а у ом е ы ов ам ами ах" 


    #Сложные лингвистические категории будем именовать на русском языке
    project = {
    "ОкончанияПрилНФ": make_endings(adj_nf),
    "ОкончанияПрил": make_endings(adj),
    "ОкончанияСущНФ": make_endings(subj_nf),
    "ОкончанияСущ": make_endings(subj),

     }
    
    
    
    project["adjs"] = load_adjs(project) # это датафрейм пандас
    project["nouns"] = load_nouns(project) # это датафрейм пандас
    return project




def get_marks_noun(token, project):

    stem, ending =  txt.trim_end_list(token.s, project['ОкончанияСущ'])
    df = project['nouns']
    marks = df[df['stem'] == stem]
    
    if token.s!=stem: #Ищем также по полному слову
        marks2 = df[df['stem'] == token.s]

        if len(marks2)>0:
            marks = pd.concat([marks, marks2], ignore_index=True)
        
    return marks, stem, ending


def is_noun(token, project):
    '''Функция ищет токен в массиве существительных'''

    if token.len<=2:
        return False

    res = get_marks_noun(token, project)

    token.temp_result = res.marks
    token.stem = res.stem            
    token.ending = res.ending            

    return len(res.marks)>0


def get_stem_adj(string):

    stem, ending = txt.trim_end_list(string, get_endings_adj()) 
    
    return stem



def get_marks_adj(token, project):

    stem, ending =  txt.trim_end_list(token.s, project['ОкончанияПрил'])

    df = project['adjs']

    result = []
    #прилагательыне ищем по концу основы
    for length in range(len(stem), 2, -1):
        suffix = stem[-length:]  # Суффикс: "светложёлтый" → "жёлтый"
        result = df[df['stem'] == suffix]
        if len(result)>0:
            break

    return result, stem, ending


def is_adj(token, project):
    '''Функция ищет токен в массиве прилагательных'''

    if token.len<=2:
        return False
    
    res = get_marks_adj(token, project)

    token.stem = res.stem            
    token.ending = res.ending            
    token.temp_result = res.marks

    return len(res.marks)>0
    
