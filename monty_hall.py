import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO
import base64

class MontyHallSimulator:
    def __init__(self):
        self.results_history = []
        
    def simulate_game(self, switch_doors, num_simulations=1000):
        """
        Симуляция игры Монти Холла
        
        Args:
            switch_doors (bool): Меняет ли игрок дверь
            num_simulations (int): Количество симуляций
            
        Returns:
            dict: Результаты симуляции
        """
        wins = 0
        losses = 0
        win_percentages = []
        
        for i in range(num_simulations):
            # 1. Приз за случайной дверью (0, 1 или 2)
            prize_door = np.random.randint(0, 3)
            
            # 2. Игрок выбирает случайную дверь
            player_choice = np.random.randint(0, 3)
            
            # 3. Ведущий открывает дверь с козой
            doors = [0, 1, 2]
            
            # Двери, которые может открыть ведущий (не приз и не выбор игрока)
            available_doors = [door for door in doors 
                             if door != player_choice and door != prize_door]
            
            # Если игрок угадал с первого раза, ведущий выбирает случайную из двух оставшихся
            if player_choice == prize_door:
                host_opens = np.random.choice(available_doors)
            else:
                # Иначе ведущий открывает единственную доступную дверь с козой
                host_opens = available_doors[0]
            
            # 4. Определяем оставшуюся дверь
            remaining_doors = [door for door in doors 
                             if door != player_choice and door != host_opens]
            
            # 5. Игрок решает, менять ли выбор
            if switch_doors:
                final_choice = remaining_doors[0]
            else:
                final_choice = player_choice
            
            # 6. Проверяем результат
            if final_choice == prize_door:
                wins += 1
            else:
                losses += 1
            
            # Сохраняем текущий процент побед
            if i > 0:
                win_percentages.append(wins / i * 100)
        
        win_rate = wins / num_simulations * 100
        
        return {
            'wins': wins,
            'losses': losses,
            'total': num_simulations,
            'win_rate': win_rate,
            'win_percentages': win_percentages,
            'switch_doors': switch_doors
        }
    
    def run_comparison(self, num_simulations=10000):
        """
        Запуск сравнения стратегий: менять дверь или нет
        """
        # Симуляция без смены двери
        results_no_switch = self.simulate_game(False, num_simulations)
        
        # Симуляция со сменой двери
        results_switch = self.simulate_game(True, num_simulations)
        
        self.results_history.append({
            'no_switch': results_no_switch,
            'switch': results_switch,
            'total_simulations': num_simulations
        })
        
        return {
            'no_switch': results_no_switch,
            'switch': results_switch
        }
    
    def create_visualization(self, results):
        """
        Создание визуализаций результатов
        """
        # Устанавливаем бэкенд для matplotlib
        plt.switch_backend('Agg')
        
        figures = {}
        
        # 1. Сравнение стратегий
        fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # График 1: Столбчатая диаграмма
        strategies = ['Не менять дверь', 'Менять дверь']
        win_rates = [
            results['no_switch']['win_rate'],
            results['switch']['win_rate']
        ]
        
        bars = ax1.bar(strategies, win_rates, color=['#FF6B6B', '#4ECDC4'])
        ax1.set_ylabel('Процент побед (%)')
        ax1.set_title('Сравнение стратегий в парадоксе Монти Холла')
        ax1.set_ylim(0, 100)
        
        # Добавляем значения на столбцы
        for bar, rate in zip(bars, win_rates):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{rate:.1f}%', ha='center', va='bottom')
        
        # График 2: Круговые диаграммы
        sizes_no_switch = [results['no_switch']['wins'], results['no_switch']['losses']]
        sizes_switch = [results['switch']['wins'], results['switch']['losses']]
        labels = ['Победы', 'Поражения']
        colors = ['#4ECDC4', '#FF6B6B']
        
        ax2.pie(sizes_no_switch, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Без смены двери')
        
        # Сохраняем первый график
        buf1 = BytesIO()
        plt.savefig(buf1, format='png', bbox_inches='tight', dpi=100)
        buf1.seek(0)
        figures['comparison'] = base64.b64encode(buf1.getvalue()).decode('utf-8')
        plt.close(fig1)
        
        # 2. График сходимости вероятностей
        fig2, ax3 = plt.subplots(figsize=(10, 6))
        
        # Данные для графика сходимости
        x_range = range(1, len(results['switch']['win_percentages']) + 1)
        
        ax3.plot(x_range, results['switch']['win_percentages'], 
                label='Менять дверь', color='#4ECDC4', linewidth=2)
        
        # Теоретические вероятности
        ax3.axhline(y=66.67, color='#4ECDC4', linestyle='--', alpha=0.5, 
                   label='Теор. вер. при смене (66.7%)')
        ax3.axhline(y=33.33, color='#FF6B6B', linestyle='--', alpha=0.5,
                   label='Теор. вер. без смены (33.3%)')
        
        ax3.set_xlabel('Количество симуляций')
        ax3.set_ylabel('Процент побед (%)')
        ax3.set_title('Сходимость вероятности победы при смене двери')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        buf2 = BytesIO()
        plt.savefig(buf2, format='png', bbox_inches='tight', dpi=100)
        buf2.seek(0)
        figures['convergence'] = base64.b64encode(buf2.getvalue()).decode('utf-8')
        plt.close(fig2)
        
        # 3. Дополнительный график: распределение призов
        fig3, ax4 = plt.subplots(figsize=(8, 6))
        
        # Моделирование 1000 игр для визуализации распределения
        prize_positions = np.random.randint(0, 3, 1000)
        player_choices = np.random.randint(0, 3, 1000)
        
        # Считаем совпадения
        matches = (prize_positions == player_choices)
        match_count = np.sum(matches)
        no_match_count = 1000 - match_count
        
        sizes = [match_count, no_match_count]
        labels = ['Игрок угадал с первого раза', 'Игрок не угадал с первого раза']
        colors = ['#45B7D1', '#96CEB4']
        
        ax4.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', 
               startangle=90, explode=(0.1, 0))
        ax4.set_title('Распределение исходов при случайном выборе')
        
        buf3 = BytesIO()
        plt.savefig(buf3, format='png', bbox_inches='tight', dpi=100)
        buf3.seek(0)
        figures['distribution'] = base64.b64encode(buf3.getvalue()).decode('utf-8')
        plt.close(fig3)
        
        return figures
    
    def get_statistics(self, results):
        """
        Генерация статистики
        """
        stats = {
            'total_simulations': results['switch']['total'],
            'switch_wins': results['switch']['wins'],
            'switch_losses': results['switch']['losses'],
            'switch_win_rate': results['switch']['win_rate'],
            'no_switch_wins': results['no_switch']['wins'],
            'no_switch_losses': results['no_switch']['losses'],
            'no_switch_win_rate': results['no_switch']['win_rate'],
            'improvement': results['switch']['win_rate'] - results['no_switch']['win_rate']
        }
        
        # Добавляем объяснение
        stats['explanation'] = """
        Парадокс Монти Холла показывает, что при смене выбора двери после того, 
        как ведущий открыл одну из дверей с козой, вероятность выигрыша автомобиля 
        увеличивается с 1/3 до 2/3. Это противоречит интуитивному представлению 
        о равных шансах 50/50.
        """
        
        return stats