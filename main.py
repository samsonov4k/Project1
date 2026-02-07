# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

# Основной файл курсового проекта

import tkn, txt, mrph, lxm

import os, glob



def get_res(df):
    res = []
    for i in range(len(df)):
        word = df.iloc[i]
        res.append((word.stem+word.ending, word.gender))
    return res

    
def add_phrase(res, token1, token2):
    adj = token1.temp_result.iloc[0]
    noun = token2.temp_result.iloc[0]

    original_phrase = token1.s+" "+token2.s
    ph1 = mrph.agree_adj(token1.stem, adj.ending, noun.gender) #для прилагательных основу берём из токена
    ph2 = noun.word

    phrase = ph1+" "+ph2

    if len(token2.temp_result)>1:
        m = mrph.get_base_morphology_adj(adj.ending, token1.ending)
        print(token1.s, m, token2.s, get_res(token2.temp_result))



    #их же положим в разметку
    if phrase!=token1.string+token1.sep+token2.string:
        token1.mark = '['+phrase+'|'+token1.string
    else:
        token1.mark = '['+token1.string


    token2.mark = token2.string+']'

#    res.append((token1.s, token2.s, original_phrase, 1))
    res.append((original_phrase, phrase, 1))



def get_new_file_name(file_name):
    
    file_name = file_name.replace('\\','/')
    n = file_name.rfind("/");
    if n==-1:
        new_dir="pm3/"
        new_file_name = new_dir+file_name
    else:
        new_dir = file_name[0:n+1] + "pm3/"

        new_file_name = new_dir +file_name[n+1:]

    if not os.path.exists(new_dir):
        os.mkdir(new_dir)
        
    return new_file_name
  
def make_text(file_name, project):
    text = txt.read_text(file_name)

    text = tkn.normalize_text(text)


    comment = os.path.basename(file_name)

    #здесь согласовываем токены новым способом
    # res = []
    # for i in range(len(tokens)-1):

    #     if is_adj(tokens[i], project) and is_noun(tokens[i+1], project):
    #         add_phrase(res, tokens[i], tokens[i+1])

    #здесь согласовываем токены при помощи pymorphy3


  #  tokens = tkn.tokenize(text)



    #делаем pymorphy3 с коррекцией
    tokens = tkn.tokenize(text)

    tkn.make_phrases(tokens, comment)
    #собираем новый текст
    new_text = tkn.tokens2text(tokens)
    #пишем новый текст
    txt.write_text(new_text, txt.get_new_file_name(file_name, 'pm3plus/'))


    #делаем pymorphy3 без коррекции
    tokens = tkn.tokenize(text, False)  # указываем, что в токены не включаем активный словарь
    comment =''  # обнуляем это. Это означает, что не надо комментировать
    tkn.make_phrases(tokens, comment)
    #собираем новый текст
    new_text = tkn.tokens2text(tokens)
    #пишем новый текст
    txt.write_text(new_text, txt.get_new_file_name(file_name, 'pm3/'))





def make_texts(path, project):
    files = glob.glob(path)
    for file_name in files:
        make_text(file_name, project)


project = lxm.make_project() #загружаем активный словарь


make_texts(r'texts\*.md', project)








