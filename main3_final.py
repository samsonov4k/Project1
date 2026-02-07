# Автор Александр Самсонов, Владивосток. Лицензия AFL 3.0. Разрешено использование в образовательных и научных целях

# Модуль main_final - третья программа из пакета курсовой работы, предназначена для сопоставления результатов анализа с контрольным примером


import txt

import glob, re


from collections import Counter


#Основу данного класса написала нейросеть Perplexity
class ListsComparator:
    def __init__(self, lists, names):
        self.lists = lists
        self.names = names
        self.ground_truth = set(lists[0])  # первый список — эталон
    
    def compare(self):
        """Возвращает метрики и отличия"""
        results = {}
        
        for i, lst in enumerate(self.lists):
            test_set = set(lst)
            
            # Precision = TP / (TP + FP)
            precision = len(test_set & self.ground_truth) / len(test_set) if test_set else 1
            
            # Recall = TP / (TP + FN)  
            recall = len(test_set & self.ground_truth) / len(self.ground_truth)
            
            results[self.names[i]] = {
                'precision': precision,
                'recall': recall,
                'f1': 2 * (precision * recall) / (precision + recall) if (precision + recall) else 0,
                'only_in_test': test_set - self.ground_truth,
                'missing': self.ground_truth - test_set
            }
        
        return results
    
    def get_metrics_string(self, metrics, metrics_name):
        if metrics[metrics_name]:
            add_str = ''
            add = max(len(metrics[metrics_name])-5,0)
            if add>0:
                add_str = "... и ещё + "+str(add)
            return f'{list(metrics[metrics_name])[:5]}{add_str}'
        return ''    


    def print_report(self):
        """Красивый отчёт"""
        report = self.compare()
        
        #print("📊 СРАВНЕНИЕ СПИСКОВ (эталон: {})".format(self.names[0]))
        #print("-" * 80)
        
        for name, metrics in report.items():
            print(f"{name:12} | P:{metrics['precision']:.3f} R:{metrics['recall']:.3f} F1:{metrics['f1']:.3f}"+
                  f"   нет {self.get_metrics_string(metrics, 'missing').ljust(65)}"+
                  f"   лишние {self.get_metrics_string(metrics, 'only_in_test').ljust(65)}"
                 
                  )
        
        # print("🔍 ОТЛИЧИЯ:")
        # for name, metrics in report.items():
        #     met = self.get_metrics_string(metrics, 'only_in_test')
        #     if met:
        #         print(f"{name}: лишние: {met}")

        #     met = self.get_metrics_string(metrics, 'missing')
        #     if met:
        #         print(f"{name}: пропущены: {met}")
                
       

        print("")






def get_results(file_name, dir):
    file_name = txt.get_new_file_name(file_name, dir)

    text = txt.read_text(file_name)
    res = re.findall(r'\[([^\]]*)\]', text)    


    # удаляем из элементов массива текст в круглых и фигурных скобках
    for i in range(len(res)):
        string = res[i].lower()
        string = re.sub(r'\([^)]*\)', '', string).strip() #удаляем круглые скобки
        string = re.sub(r'\{[^)]*\}', '', string).strip() #удаляем фигурные скобки
        res[i] = string
#    print(file_name, res)

    res = [s for s in res if s]  # удаляем пустые элементы

    return res





def make_text(file_name):

    print(file_name)



    lists = []

    lists.append(get_results(file_name, '_ref/'))
    lists.append(get_results(file_name, 'pm3/'))
    lists.append(get_results(file_name, 'pm3plus/'))
    lists.append(get_results(file_name, 'mystem/'))
    lists.append(get_results(file_name, 'stanza/'))
    lists.append(get_results(file_name, 'spacy/'))


    comparator = ListsComparator(
        lists, 
        ["Эталон", "PyMorphy","PyMorphy+", "MyStem", "Stanza", "Spacy", ]
    )


    comparator.print_report()    






def make_texts(path):
    files = glob.glob(path)
    for file_name in files:
        make_text(file_name)
        #break




#make_texts(r'texts/Пастьера.md')
make_texts(r'texts/*.md')


