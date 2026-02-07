# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

import re, os

def read_text(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return f.read()
    
def write_text(text, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text)          


#ОтрезатьСКонцаМассив
def trim_end_list(string: str, endings: list[str]) -> tuple[str, str]:
    """
    Returns a tuple: (text_without_ending, matched_ending)
    """
    for ending in endings:
        if string.endswith(ending):
            return string[:-len(ending)].rstrip(), ending
    
    return string, ""


def starts_with_list(string, prefixes):
    for prefix in prefixes:
        if string.startsswith(prefix):
            return True
    return False


#СтрЗаканчиваетсяНаМассив
def ends_with_list(string, suffixes):
    for suffix in suffixes:
        if string.endswith(suffix):
            return True
    return False


#строка feats от Stanza в словарь
def get_feats(feats_string):
    """
    Конвертирует строку UD feats в словарь.
    'Animacy=Inan|Case=Nom|Gender=Fem|Number=Sing' 
    → {'animacy': 'inan', 'case': 'nom', 'gender': 'fem', 'number': 'sing'}
    """
    if not feats_string or feats_string == '_':
        return {}
    
    result = {}
    # Разделяем по | и приводим к нижнему регистру
    pairs = feats_string.lower().split('|')
    
    for pair in pairs:
        if '=' in pair:
            key, value = pair.split('=', 1)  # maxsplit=1 для значений с =
            result[key] = value
    
    return result



#строка конвертирует gr от MyStem в список картежей (словарь, исходник)
def gr2feats_list(string):

# A=(вин,ед,полн,муж,неод|им,ед,полн,муж)
# A=(вин,мн,полн,неод|им,мн,полн)
# A=(пр,мн,полн|вин,мн,полн,од|род,мн,полн)
# A=ед,кр,муж
# A=срав
# ADV,прдк=
# ADV=
# ADVPRO=
# APRO=(вин,ед,муж,неод|им,ед,муж)
# CONJ=
# NUM=(вин,муж,неод|им,муж|вин,сред|им,сред)
# PR=
# S,гео,муж,неод=пр,ед
# S,жен,неод=(вин,мн|род,ед|им,мн)
# S,жен,неод=вин,ед
# S,жен,неод=им,ед
# S,жен,неод=род,мн
# S,имя,муж,од=(пр,мн|пр,ед|вин,мн|вин,ед|дат,мн|дат,ед|род,мн|род,ед|твор,мн|твор,ед|им,мн|им,ед)
# S,имя,муж,од=им,мн
# S,имя,муж,од=пр,ед
# S,муж,неод=(вин,ед|им,ед)
# S,муж,неод=(вин,ед|род,мн|им,ед)
# S,муж,неод=(дат,ед|местн,ед)
# S,муж,неод=род,ед
# S,муж,неод=твор,ед
# S,муж,од=им,ед
# S,муж,од=им,мн
# S,сред,неод=(вин,ед|им,ед)
# S,сред,неод=род,мн
# S,фам,муж,од=им,ед
# SPRO,ед,2-л=(пр|дат)
# SPRO,ед,2-л=им
# SPRO,ед,3-л,муж=(вин|род)
# SPRO,ед,3-л,муж=им
# V,несов,нп=ед,пов,2-л
# V,несов,нп=непрош,ед,изъяв,3-л
# V,несов,нп=прош,ед,изъяв,сред
# V,несов,нп=прош,мн,изъяв
# V,несов,пе=непрош,ед,изъяв,1-л
# V,несов,пе=непрош,ед,изъяв,3-л
# V,нп=прош,ед,изъяв,муж,сов
# V,пе=непрош,ед,изъяв,3-л,несов
# V,сов,нп=прош,ед,изъяв,муж
# V,сов,пе=прош,ед,изъяв,муж
# V,сов=непрош,ед,изъяв,3-л
# V=прош,ед,изъяв,муж,сов

#очевидно здесь логика такая. Перед равно данные по всей лексеме, после - по словоформе

    m=string.split('=')
    s0=m[0]
    if len(m)>0:
        s1 = m[1]
    else:
        s1 = ''

    s1_  = s1.strip('()').split('|')

    res = []
    for s1__ in s1_:
        d = {}

        m0 = s0.split(',')
        m1 = s1__.split(',')
        d['pos']=m0[0]
        d['case']=''
        d['number']=''
        d['gender']=''
        

        for f in m0[1:]:
            if f=='муж' or f=='жен' or f=='сред':
                d['gender']=f

        for f in m1:
            if f=='муж' or f=='жен' or f=='сред':
                d['gender']=f
            elif f=='ед' or f=='мн':
                d['number']=f
            elif f=='им' or f=='род' or f=='дат' or f=='вин' or f=='твор' or f=='пр':
                d['case']=f

        src = f'{s0} {s1__}'.strip() 
        res.append((d, src))

    return(res)        


def glue_punct(text):
    '''Функция притягивает знаки препинания к словам в конце этапа сборки текста. 
    Важно для случаев, когда мы собирали текст через пробел не хная разделителя
    Используется для stanza'''

    punctuation = r'.,!?;:»)/]}'
    for sign in punctuation:
        text = text.replace(' '+sign, sign)

    punctuation = r'«(/[{'
    for sign in punctuation:
        text = text.replace(sign+' ', sign)

    return text


        
def starts_by_num(string):
    if string=='':
        False
    return string[0].isdigit()



def split_by_seps(text, seps, type=""):
    '''Вспомогательная функция, используемая для токенизации. 
    Функция делит текст по строке разделителей в seps. Каждый разделитеь становится отдельным токеном. 
    В seps будет передана строка со знаками пунктуации.
    
    Пример: "ура!" поделится на ['ура','!'] 
    в том случае, если символ "!" будет в строке seps  '''

    # Находим все позиции заголовков
    matches = list(re.finditer(f'[{re.escape(seps)}]', text)) #re.escape экранирует символы


    if type == "start": # бьём по разделителю в начале
        positions = [m.start() for m in matches]
    elif type == "end": # бьём по разделителю в конце
        positions = [m.end() for m in matches] 
    else:
        positions = [] # бьём по разделителю в начале и конце
        for m in matches:
            positions.append(m.start())
            positions.append(m.end())

    positions = [0]+positions+[len(text)]


    # Разделяем по позициям
    strings = []  # Создаём пустой список для глав

    # Проходим по всем парам соседних позиций
    for i in range(len(positions)-1):  # от 0 до предпоследнего индекса
        start_pos = positions[i]       # Начало текущего среза
        end_pos = positions[i+1]       # Конец текущего среза
        
        # Извлекаем кусок текста между позициями
        string = text[start_pos:end_pos]
        if string.strip()!='':
            strings.append(string)


    return strings





# функция используется во всех файлах проекта для получения имени файла с подкаталогом, для вывода и анализа результатов
def get_new_file_name(file_name, param_dir):
    '''Функция возвращает новое имя файла с учётом подкаталога'''
    
    file_name = file_name.replace('\\','/')
    n = file_name.rfind("/");
    if n==-1:
        new_dir = param_dir
        new_file_name = new_dir+file_name
    else:
        new_dir = file_name[0:n+1] + param_dir

        new_file_name = new_dir +file_name[n+1:]

    if not os.path.exists(new_dir):
        os.mkdir(new_dir)
        
    return new_file_name
