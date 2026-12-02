import tkinter as tk
from tkinter import ttk
import os
import subprocess
import json
import serial
import time
import threading
from PIL import Image, ImageTk

class TrajectoryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Управление траекторией робота")
        self.root.geometry("1300x850")
        self.root.configure(bg='#f0f0f0')
        
        # Переменные
        self.points_data_cartesian = []
        self.points_data_generalized = []
        self.current_mode = "coordinates"
        self.trajectory_data = None
        self.arduino = None
        
        # === СТИЛИ ===
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Success.TButton', foreground='green')
        style.configure('Danger.TButton', foreground='red')
        
        # === ЗАГОЛОВОК ===
        title_frame = tk.Frame(root, bg='#2c3e50', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        title_label = tk.Label(title_frame, text="🤖 УПРАВЛЕНИЕ ТРАЕКТОРИЕЙ 5-ЗВЕННОГО РОБОТА", 
                               font=('Arial', 16, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(expand=True)
        
        # === ОСНОВНОЙ КОНТЕЙНЕР ===
        main_container = tk.Frame(root, bg='#f0f0f0')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # === ЛЕВАЯ ПАНЕЛЬ (ВВОД ДАННЫХ) ===
        left_panel = tk.Frame(main_container, bg='#f0f0f0')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # ---- Режим ввода ----
        mode_frame = ttk.LabelFrame(left_panel, text="📌 Режим ввода")
        mode_frame.pack(fill='x', pady=(0, 10))
        
        self.input_mode = tk.StringVar(value="coordinates")
        ttk.Radiobutton(mode_frame, text="Декартовы координаты (X, Y, Z, α, β, γ)", 
                       variable=self.input_mode, value="coordinates", 
                       command=self.switch_mode).pack(anchor='w', padx=10, pady=5)
        ttk.Radiobutton(mode_frame, text="Обобщенные координаты (Q1, Q2, Q3, Q4, Q5)", 
                       variable=self.input_mode, value="generalized", 
                       command=self.switch_mode).pack(anchor='w', padx=10, pady=5)
        
        # ---- Количество точек ----
        points_frame = ttk.LabelFrame(left_panel, text="🔢 Количество точек")
        points_frame.pack(fill='x', pady=(0, 10))
        
        points_row = tk.Frame(points_frame, bg='#f0f0f0')
        points_row.pack(padx=10, pady=10)
        tk.Label(points_row, text="Количество точек (N):", font=('Arial', 10)).pack(side='left')
        self.n_points_entry = ttk.Entry(points_row, width=10, font=('Arial', 10))
        self.n_points_entry.pack(side='left', padx=10)
        self.generate_btn = ttk.Button(points_row, text="Создать поля", command=self.generate_fields)
        self.generate_btn.pack(side='left')
        
        # ---- Динамические поля (скролл) ----
        self.points_container = ttk.LabelFrame(left_panel, text="📊 Координатные системы")
        self.points_container.pack(fill='both', expand=True, pady=(0, 10))
        
        # Canvas для прокрутки
        self.canvas = tk.Canvas(self.points_container, bg='#f0f0f0', height=350)
        scrollbar = ttk.Scrollbar(self.points_container, orient='vertical', command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#f0f0f0')
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor='nw')
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.points_frame = self.scrollable_frame
        
        # ---- Параметры времени ----
        time_frame = ttk.LabelFrame(left_panel, text="⏱️ Параметры времени")
        time_frame.pack(fill='x')
        time_row = tk.Frame(time_frame, bg='#f0f0f0')
        time_row.pack(padx=10, pady=10)
        tk.Label(time_row, text="Время между точками (с):", font=('Arial', 10)).pack(side='left')
        self.time_entry = ttk.Entry(time_row, width=10, font=('Arial', 10))
        self.time_entry.pack(side='left', padx=10)
        
        # === ПРАВАЯ ПАНЕЛЬ (УПРАВЛЕНИЕ И СТАТУС) ===
        right_panel = tk.Frame(main_container, bg='#f0f0f0', width=400)
        right_panel.pack(side='right', fill='both', padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # ---- Кнопки управления ----
        control_frame = ttk.LabelFrame(right_panel, text="🎮 Управление")
        control_frame.pack(fill='x', pady=(0, 10))
        
        btn_style = {'width': 25, 'pady': 8}
        self.save_btn = ttk.Button(control_frame, text="💾 1. СОХРАНИТЬ ТОЧКИ", command=self.save_points)
        self.save_btn.pack(padx=10, pady=5)
        self.save_btn.config(state='disabled')
        
        self.matlab_btn = ttk.Button(control_frame, text="🔬 2. ЗАПУСТИТЬ MATLAB", command=self.run_matlab)
        self.matlab_btn.pack(padx=10, pady=5)
        self.matlab_btn.config(state='disabled')
        
        self.show_btn = ttk.Button(control_frame, text="📊 3. ПОКАЗАТЬ ТРАЕКТОРИЮ", command=self.show_trajectory)
        self.show_btn.pack(padx=10, pady=5)
        self.show_btn.config(state='disabled')
        
        self.arduino_btn = ttk.Button(control_frame, text="🤖 4. ОТПРАВИТЬ В ARDUINO", command=self.send_to_arduino)
        self.arduino_btn.pack(padx=10, pady=5)
        self.arduino_btn.config(state='disabled')
        
        self.full_btn = ttk.Button(control_frame, text="🚀 ПОЛНАЯ АВТОМАТИЗАЦИЯ", command=self.full_automation)
        self.full_btn.pack(padx=10, pady=5)
        self.full_btn.config(state='disabled')
        
        # ---- Статус лог ----
        log_frame = ttk.LabelFrame(right_panel, text="📝 Статус выполнения")
        log_frame.pack(fill='both', expand=True)
        
        self.log_text = tk.Text(log_frame, height=12, font=('Consolas', 9), wrap='word')
        scroll_log = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll_log.set)
        self.log_text.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        scroll_log.pack(side='right', fill='y')
        
        # ---- Прогресс бар ----
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(right_panel, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill='x', pady=(10, 0))
        
        # ---- Статусная строка ----
        status_frame = tk.Frame(root, bg='#2c3e50', height=30)
        status_frame.pack(fill='x', side='bottom')
        self.status_label = tk.Label(status_frame, text="Готов к работе", bg='#2c3e50', fg='white', anchor='w')
        self.status_label.pack(fill='x', padx=10, pady=5)
        
        self.save_btn.config(state='disabled')
        self.full_btn.config(state='disabled')
    
    def log(self, message, level='INFO'):
        colors = {'INFO': 'black', 'SUCCESS': 'green', 'ERROR': 'red', 'WARNING': 'orange'}
        color = colors.get(level, 'black')
        self.log_text.insert(tk.END, f"{message}\n", color)
        self.log_text.see(tk.END)
        self.status_label.config(text=message[:80])
        print(message)
    
    def update_progress(self, value, message=""):
        self.progress_var.set(value)
        if message:
            self.log(message)
        self.root.update_idletasks()
    
    def switch_mode(self):
        self.current_mode = self.input_mode.get()
        if hasattr(self, 'n_points_entry') and self.n_points_entry.get():
            self.generate_fields()
    
    def generate_fields(self):
        for widget in self.points_frame.winfo_children():
            widget.destroy()
        
        self.points_data_cartesian = []
        self.points_data_generalized = []
        
        try:
            n = int(self.n_points_entry.get())
        except ValueError:
            n = 0
        
        if n <= 0:
            self.log("Введите корректное количество точек!", 'WARNING')
            return
        
        if self.current_mode == "coordinates":
            headers = ["Точка", "X", "Y", "Z", "α", "β", "γ"]
        else:
            headers = ["Точка", "Q1", "Q2", "Q3", "Q4", "Q5"]
        
        for col, header in enumerate(headers):
            tk.Label(self.points_frame, text=header, font=('Arial', 10, 'bold'), 
                    bg='#f0f0f0').grid(row=0, column=col, padx=5, pady=5)
        
        for i in range(n):
            if self.current_mode == "coordinates":
                point = {}
                tk.Label(self.points_frame, text=f"{i+1}", bg='#f0f0f0').grid(row=i+1, column=0, padx=5, pady=2)
                
                for j, key in enumerate(['x', 'y', 'z', 'alpha', 'beta', 'gamma']):
                    entry = ttk.Entry(self.points_frame, width=10)
                    entry.grid(row=i+1, column=j+1, padx=5, pady=2)
                    point[key] = entry
                self.points_data_cartesian.append(point)
            else:
                point = {}
                tk.Label(self.points_frame, text=f"{i+1}", bg='#f0f0f0').grid(row=i+1, column=0, padx=5, pady=2)
                
                for j in range(5):
                    entry = ttk.Entry(self.points_frame, width=10)
                    entry.grid(row=i+1, column=j+1, padx=5, pady=2)
                    point[f'q{j+1}'] = entry
                self.points_data_generalized.append(point)
        
        self.save_btn.config(state='normal')
        self.full_btn.config(state='normal')
        self.log(f"✅ Создано {n} полей для ввода", 'SUCCESS')
    
    def save_points(self):
        time_between = self.time_entry.get() or "1"
        
        if self.current_mode == "coordinates":
            if not self.points_data_cartesian:
                self.log("Нет данных для сохранения!", 'ERROR')
                return
            
            with open('coordinates1.txt', 'w') as f:
                f.write("Point,X,Y,Z,Alpha,Beta,Gamma,Time\n")
                for i, point in enumerate(self.points_data_cartesian):
                    x = point['x'].get() or "0"
                    y = point['y'].get() or "0"
                    z = point['z'].get() or "0"
                    alpha = point['alpha'].get() or "0"
                    beta = point['beta'].get() or "0"
                    gamma = point['gamma'].get() or "0"
                    f.write(f"{i+1},{x},{y},{z},{alpha},{beta},{gamma},{time_between}\n")
            
            self.log(f"✅ Сохранено {len(self.points_data_cartesian)} точек в coordinates1.txt", 'SUCCESS')
            self.matlab_btn.config(state='normal')
        else:
            if not self.points_data_generalized:
                self.log("Нет данных для сохранения!", 'ERROR')
                return
            
            with open('generalized_coordinates1.txt', 'w') as f:
                f.write("Point,Q1,Q2,Q3,Q4,Q5,Time\n")
                for i, point in enumerate(self.points_data_generalized):
                    q1 = point['q1'].get() or "0"
                    q2 = point['q2'].get() or "0"
                    q3 = point['q3'].get() or "0"
                    q4 = point['q4'].get() or "0"
                    q5 = point['q5'].get() or "0"
                    f.write(f"{i+1},{q1},{q2},{q3},{q4},{q5},{time_between}\n")
            
            self.log(f"✅ Сохранено {len(self.points_data_generalized)} точек в generalized_coordinates1.txt", 'SUCCESS')
            self.matlab_btn.config(state='normal')
    
    def run_matlab(self):
        self.update_progress(20, "🔬 Запуск MATLAB...")
        self.log("Запуск MATLAB для расчета траектории...")
        
        matlab_script = "C:/Users/User/PyCharmMiscProject/trajectory_script.m"
        
        if not os.path.exists(matlab_script):
            self.log(f"❌ Файл {matlab_script} не найден!", 'ERROR')
            return False
        
        try:
            result = subprocess.run(
                ['matlab', '-batch', f'run("{matlab_script}"); exit', '-nosplash', '-nodisplay'],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                self.update_progress(60, "✅ MATLAB расчет завершен")
                self.log("✅ MATLAB успешно выполнил расчет", 'SUCCESS')
                self.show_btn.config(state='normal')
                self.arduino_btn.config(state='normal')
                return True
            else:
                self.log(f"❌ Ошибка MATLAB: {result.stderr}", 'ERROR')
                return False
        except subprocess.TimeoutExpired:
            self.log("❌ MATLAB работал слишком долго (>120 сек)", 'ERROR')
            return False
        except Exception as e:
            self.log(f"❌ Ошибка: {e}", 'ERROR')
            return False
    
    def show_trajectory(self):
        if not os.path.exists('trajectory.png'):
            self.log("❌ Файл trajectory.png не найден!", 'ERROR')
            return
        
        self.update_progress(80, "📊 Открытие графика...")
        
        img_window = tk.Toplevel(self.root)
        img_window.title("3D Траектория движения")
        img_window.geometry("900x700")
        img_window.configure(bg='white')
        
        pil_img = Image.open('trajectory.png')
        pil_img = pil_img.resize((850, 600), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(pil_img)
        
        label = tk.Label(img_window, image=tk_img, bg='white')
        label.image = tk_img
        label.pack(pady=10)
        
        info_frame = tk.Frame(img_window, bg='white')
        info_frame.pack()
        tk.Label(info_frame, text="Траектория рассчитана MATLAB", font=('Arial', 10), 
                bg='white', fg='green').pack()
        
        ttk.Button(info_frame, text="Закрыть", command=img_window.destroy).pack(pady=5)
        
        self.log("✅ График траектории открыт", 'SUCCESS')
    
    def send_to_arduino(self):
        if not os.path.exists('trajectory_results.json'):
            self.log("❌ Файл trajectory_results.json не найден!", 'ERROR')
            return
        
        with open('trajectory_results.json', 'r') as f:
            data = json.load(f)
        
        total = len(data['q1'])
        self.log(f"📤 Отправка {total} точек в Arduino...")
        
        try:
            self.arduino = serial.Serial('COM4', 115200, timeout=1)
            time.sleep(2)
            self.log("✅ Подключено к Arduino", 'SUCCESS')
        except Exception as e:
            self.log(f"❌ Arduino не найден: {e}", 'ERROR')
            return
        
        for i in range(total):
            cmd = f"{data['q1'][i]:.2f} {data['q2'][i]:.2f} {data['q3'][i]:.2f} {data['q4'][i]:.2f} {data['q5'][i]:.2f}\n"
            self.arduino.write(cmd.encode())
            
            if i % 100 == 0:
                percent = (i / total) * 100
                self.update_progress(80 + percent * 0.2, f"Отправка: {i}/{total} ({percent:.0f}%)")
            
            time.sleep(0.05)
        
        self.arduino.close()
        self.update_progress(100, "✅ Отправка завершена!")
        self.log(f"✅ Отправлено {total} точек в Arduino!", 'SUCCESS')
    
    def full_automation(self):
        self.update_progress(0, "🚀 Запуск полной автоматизации...")
        self.log("="*50, 'INFO')
        self.log("🚀 ПОЛНАЯ АВТОМАТИЗАЦИЯ", 'SUCCESS')
        self.log("="*50, 'INFO')
        
        self.save_points()
        if self.run_matlab():
            self.show_trajectory()
            self.send_to_arduino()
        
        self.update_progress(100, "✅ ВСЕ ЗАВЕРШЕНО!")
        self.log("="*50, 'SUCCESS')
        self.log("✅ ПРОГРАММА ЗАВЕРШИЛА РАБОТУ", 'SUCCESS')
        self.log("="*50, 'SUCCESS')


if __name__ == "__main__":
    root = tk.Tk()
    app = TrajectoryGUI(root)
    root.mainloop()
