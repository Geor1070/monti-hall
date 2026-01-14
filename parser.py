import requests
from bs4 import BeautifulSoup
import re

class WikipediaParser:
    def __init__(self):
        self.url = "https://ru.wikipedia.org/wiki/Парадокс_Монти_Холла"
        
    def fetch_monty_hall_info(self):
        """
        Парсинг информации о парадоксе Монти Холла из Википедии
        """
        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Извлекаем основную информацию
            info = {
                'title': '',
                'description': '',
                'history': '',
                'solution': '',
                'controversy': ''
            }
            
            # Заголовок
            title_elem = soup.find('h1', {'id': 'firstHeading'})
            if title_elem:
                info['title'] = title_elem.text.strip()
            
            # Основной текст (первые несколько абзацев)
            content_div = soup.find('div', {'id': 'mw-content-text'})
            if content_div:
                paragraphs = content_div.find_all('p')
                
                # Собираем первые 5 значимых абзацев
                meaningful_paras = []
                for p in paragraphs:
                    text = p.text.strip()
                    if (len(text) > 100 and 
                        not text.startswith('[') and 
                        'редактировать' not in text):
                        meaningful_paras.append(text)
                        if len(meaningful_paras) >= 5:
                            break
                
                info['description'] = ' '.join(meaningful_paras)
            
            # Поиск ключевых разделов
            all_text = content_div.text if content_div else ''
            
            # История
            history_match = re.search(r'(История|Историческая справка).*?(?=\n\n|\n===)', 
                                    all_text, re.DOTALL | re.IGNORECASE)
            if history_match:
                info['history'] = history_match.group(0)[:1000] + "..."
            
            # Решение
            solution_match = re.search(r'(Решение|Объяснение).*?(?=\n\n|\n===)', 
                                      all_text, re.DOTALL | re.IGNORECASE)
            if solution_match:
                info['solution'] = solution_match.group(0)[:1000] + "..."
            
            # Споры
            controversy_match = re.search(r'(Споры|Дискуссии).*?(?=\n\n|\n===)', 
                                         all_text, re.DOTALL | re.IGNORECASE)
            if controversy_match:
                info['controversy'] = controversy_match.group(0)[:1000] + "..."
            
            return info
            
        except Exception as e:
            print(f"Ошибка при парсинге: {e}")
            
            # Возвращаем информацию по умолчанию
            return {
                'title': 'Парадокс Монти Холла',
                'description': """
                Парадокс Монти Холла — одна из известных задач теории вероятностей, 
                решение которой, на первый взгляд, противоречит здравому смыслу. 
                Задача формулируется как описание гипотетической игры, 
                основанной на американской телеигре Let's Make a Deal.
                
                Суть парадокса: представьте, что вы стали участником игры, в которой 
                вам нужно выбрать одну из трёх дверей. За одной из дверей находится автомобиль, 
                за двумя другими — козы. После того, как вы выберете дверь, ведущий, 
                который знает, что находится за дверями, открывает одну из оставшихся дверей, 
                за которой находится коза, и затем предлагает вам изменить свой выбор. 
                Увеличивает ли смена двери шансы на выигрыш автомобиля?
                """,
                'history': """
                Задача впервые была сформулирована Стивом Селвином в 1975 году, 
                но стала широко известна благодаря колонке Мэрилин вос Савант 
                в журнале Parade в 1990 году. Решение, предложенное вос Савант, 
                вызвало бурную дискуссию среди математиков и широкой публики.
                """,
                'solution': """
                Решение парадокса: при смене выбора вероятность выигрыша составляет 2/3, 
                тогда как при сохранении первоначального выбора — только 1/3. 
                Это можно объяснить тем, что, открывая дверь с козой, ведущий 
                предоставляет дополнительную информацию, которая меняет вероятности.
                """,
                'controversy': """
                После публикации решения парадокса в журнале Parade тысячи читателей, 
                включая многих учёных с докторскими степенями, писали гневные письма, 
                утверждая, что вос Савант ошибается. Однако многочисленные компьютерные 
                симуляции подтвердили правильность её решения.
                """
            }
    
    def get_formatted_info(self):
        """
        Получение отформатированной информации для отображения
        """
        info = self.fetch_monty_hall_info()
        
        formatted = f"""
        <h2>{info['title']}</h2>
        
        <h3>Описание</h3>
        <p>{info['description']}</p>
        
        <h3>История</h3>
        <p>{info['history']}</p>
        
        <h3>Решение парадокса</h3>
        <p>{info['solution']}</p>
        
        <h3>Споры и дискуссии</h3>
        <p>{info['controversy']}</p>
        """
        
        return formatted