import tkinter as tk
from tkinter import messagebox
import random
import sys

# --- 1. ЗАГРУЗКА БАНКА ВОПРОСОВ ---
try:
    from questions import questions 
    QUESTIONS_BANK = questions
except ImportError:
    messagebox.showerror("Ошибка загрузки", 
                         "Не найден файл 'questions.py' или список 'questions' внутри него.")
    sys.exit()

NUMBER_OF_QUESTIONS = 20
TOTAL_QUESTIONS_AVAILABLE = len(QUESTIONS_BANK)

if TOTAL_QUESTIONS_AVAILABLE < NUMBER_OF_QUESTIONS:
    messagebox.showerror("Ошибка данных", 
                         f"В банке всего {TOTAL_QUESTIONS_AVAILABLE} вопросов. Для теста нужно {NUMBER_OF_QUESTIONS}.")
    sys.exit()


class QuizApp:
    def __init__(self, master):
        self.master = master
        master.title("Тестирование")
        master.geometry("750x550")
        master.configure(bg="#F9F9F9")
        master.resizable(False, False)

        self.current_question_index = 0
        self.user_answers = {}
        self.mistakes = []

        self.test_questions = random.sample(QUESTIONS_BANK, NUMBER_OF_QUESTIONS)
        self.selected_option = tk.StringVar()
        self.selected_option.set(None)

        # --- Виджеты ---
        self.q_number_label = tk.Label(master, text="", font=('San Francisco', 16, 'bold'), bg="#F9F9F9")
        self.q_number_label.pack(pady=(20,10))

        self.q_text_label = tk.Label(master, text="", wraplength=700, justify=tk.LEFT, font=('San Francisco', 14), bg="#F9F9F9")
        self.q_text_label.pack(pady=10, padx=20)

        self.options_frame = tk.Frame(master, bg="#F9F9F9")
        self.options_frame.pack(pady=10, padx=20, fill='x')

        self.next_button = tk.Button(master, text="Далее", command=self.next_question, 
                                     font=('San Francisco', 14, 'bold'), width=20, 
                                     bg='#007AFF', fg='white', activebackground='#005BBB', bd=0, relief='ridge')
        self.next_button.pack(pady=30)

        self.display_question()

    def display_question(self):
        if self.current_question_index >= NUMBER_OF_QUESTIONS:
            self.show_results()
            return

        current_q_data = self.test_questions[self.current_question_index]
        q_num = self.current_question_index + 1

        self.q_number_label.config(text=f"Вопрос {q_num} из {NUMBER_OF_QUESTIONS}")
        self.q_text_label.config(text=current_q_data["question"])

        for widget in self.options_frame.winfo_children():
            widget.destroy()

        self.selected_option.set(None)
        options = current_q_data["options"]
        random.shuffle(options)

        for option in options:
            rb = tk.Radiobutton(self.options_frame, text=option, variable=self.selected_option, 
                                value=option, anchor='w', justify=tk.LEFT, wraplength=680,
                                font=('San Francisco', 13), bg="#F9F9F9", activebackground="#F0F0F0", 
                                highlightthickness=0, bd=0)
            rb.pack(fill='x', pady=6, ipady=4)

        if self.current_question_index == NUMBER_OF_QUESTIONS - 1:
            self.next_button.config(text="Завершить тест", bg='#FF3B30', activebackground='#C1271D')
        else:
            self.next_button.config(text="Далее", bg='#007AFF', activebackground='#005BBB')

    def next_question(self):
        user_answer = self.selected_option.get()
        if user_answer == 'None':
            messagebox.showwarning("Внимание", "Пожалуйста, выберите один из вариантов ответа.")
            return

        q_id = self.test_questions[self.current_question_index]["id"]
        self.user_answers[q_id] = user_answer

        self.current_question_index += 1
        self.display_question()

    def calculate_results(self):
        correct_count = 0
        self.mistakes = []

        for q_data in self.test_questions:
            q_id = q_data["id"]
            correct_answer = q_data["answer"]
            user_answer = self.user_answers.get(q_id, "Ответ не выбран")

            if user_answer == correct_answer:
                correct_count += 1
            else:
                self.mistakes.append({
                    "id": q_id,
                    "question_text": q_data["question"],
                    "user_answer": user_answer,
                    "correct_answer": correct_answer
                })

        incorrect_count = NUMBER_OF_QUESTIONS - correct_count
        score_percent = (correct_count / NUMBER_OF_QUESTIONS) * 100
        return correct_count, incorrect_count, score_percent

    def show_results(self):
        correct, incorrect, score = self.calculate_results()
        self.master.destroy()

        results_window = tk.Tk()
        results_window.title("Результаты теста")
        results_window.geometry("750x700")
        results_window.configure(bg="#F9F9F9")

        tk.Label(results_window, text="🎉 Тест завершен! Ваши результаты:", 
                 font=('San Francisco', 18, 'bold'), fg='#007AFF', bg="#F9F9F9").pack(pady=20)

        result_text = (
            f"✅ Правильных ответов: {correct} из {NUMBER_OF_QUESTIONS}\n"
            f"❌ Неправильных ответов: {incorrect}\n"
            f"💯 Оценка: {score:.2f} %"
        )
        tk.Label(results_window, text=result_text, justify=tk.LEFT, 
                 font=('San Francisco', 14), bg="#F9F9F9").pack(pady=10, padx=30, anchor='w')

        tk.Label(results_window, text="\nСписок допущенных ошибок:", 
                 font=('San Francisco', 15, 'bold'), fg='#FF3B30', bg="#F9F9F9").pack(pady=10)

        if not self.mistakes:
            tk.Label(results_window, text="🥳 Поздравляем! Вы не допустили ни одной ошибки!", 
                     font=('San Francisco', 13), bg="#F9F9F9").pack(pady=10)
        else:
            error_frame = tk.Frame(results_window, bg="#F9F9F9")
            error_frame.pack(pady=10, padx=30, fill='both', expand=True)

            scrollbar = tk.Scrollbar(error_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            error_list_text = tk.Text(error_frame, wrap=tk.WORD, yscrollcommand=scrollbar.set, font=('San Francisco', 12))
            scrollbar.config(command=error_list_text.yview)

            for i, mistake in enumerate(self.mistakes):
                error_info = (
                    f"--- Ошибка {i+1} (Вопрос ID: {mistake['id']}) ---\n"
                    f"Вопрос: {mistake['question_text']}\n"
                    f"Ваш ответ: {mistake['user_answer']}\n"
                    f"Правильный ответ: {mistake['correct_answer']}\n\n"
                )
                error_list_text.insert(tk.END, error_info)

            error_list_text.config(state=tk.DISABLED)
            error_list_text.pack(fill='both', expand=True)

        results_window.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()