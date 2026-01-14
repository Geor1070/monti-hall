from flask import Flask, render_template, request, jsonify
from monty_hall import MontyHallSimulator
from parser import WikipediaParser
import json

app = Flask(__name__)

# Инициализация симулятора и парсера
simulator = MontyHallSimulator()
parser = WikipediaParser()

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/run_simulation', methods=['POST'])
def run_simulation():
    """Запуск симуляции"""
    try:
        # Получаем количество симуляций из запроса
        data = request.get_json()
        num_simulations = int(data.get('simulations', 10000))
        
        # Запускаем симуляцию
        results = simulator.run_comparison(num_simulations)
        
        # Создаем визуализации
        figures = simulator.create_visualization(results)
        
        # Получаем статистику
        stats = simulator.get_statistics(results)
        
        # Получаем информацию из Википедии
        wiki_info = parser.get_formatted_info()
        
        # Формируем ответ
        response = {
            'success': True,
            'results': results,
            'stats': stats,
            'figures': figures,
            'wiki_info': wiki_info
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/get_wiki_info')
def get_wiki_info():
    """Получение информации из Википедии"""
    try:
        info = parser.get_formatted_info()
        return jsonify({
            'success': True,
            'info': info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)