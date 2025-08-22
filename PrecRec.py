import tkinter as tk
from tkinter import messagebox, simpledialog
import time, random


class Speaker:
    def __init__(self, name):
        self.name = name
        self.speeches = 0
        self.questions = 0
        self.last_spoke = 0
        self.last_asked = 0

    def record_speech(self):
        self.speeches += 1
        self.last_spoke = time.time()

    def undo_speech(self):
        if self.speeches > 0:
            self.speeches -= 1
        self.last_spoke = 0 if self.speeches == 0 else self.last_spoke

    def record_question(self):
        self.questions += 1
        self.last_asked = time.time()

    def undo_question(self):
        if self.questions > 0:
            self.questions -= 1
        self.last_asked = 0 if self.questions == 0 else self.last_asked


class CongressPOApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Congress PO Tracker")

        self.speakers = {}
        self.speech_order = []     # maintains order for speeches
        self.question_order = []   # maintains order for questions
        self.log = []              # stores actions for undo

        # --- UI ---
        self.name_entry = tk.Entry(root, width=30)
        self.name_entry.grid(row=0, column=0, padx=5, pady=5)

        self.add_button = tk.Button(root, text="Add Speaker", command=self.add_speaker)
        self.add_button.grid(row=0, column=1, padx=5, pady=5)

        self.remove_button = tk.Button(root, text="Remove Speaker", command=self.remove_speaker)
        self.remove_button.grid(row=0, column=2, padx=5, pady=5)

        self.speech_listbox = tk.Listbox(root, selectmode=tk.MULTIPLE, width=45, height=10)
        self.speech_listbox.grid(row=1, column=0, columnspan=3, padx=5, pady=5)
        tk.Label(root, text="Speeches").grid(row=1, column=3)

        self.question_listbox = tk.Listbox(root, selectmode=tk.MULTIPLE, width=45, height=10)
        self.question_listbox.grid(row=2, column=0, columnspan=3, padx=5, pady=5)
        tk.Label(root, text="Questions").grid(row=2, column=3)

        self.record_speech_btn = tk.Button(root, text="Record Speech", command=self.record_speech)
        self.record_speech_btn.grid(row=3, column=0, padx=5, pady=5)

        self.record_question_btn = tk.Button(root, text="Record Question", command=self.record_question)
        self.record_question_btn.grid(row=3, column=1, padx=5, pady=5)

        self.priority_speech_btn = tk.Button(root, text="Select Speech", command=lambda: self.calculate_priority("speech"))
        self.priority_speech_btn.grid(row=4, column=0, padx=5, pady=5)

        self.priority_question_btn = tk.Button(root, text="Select Question", command=lambda: self.calculate_priority("question"))
        self.priority_question_btn.grid(row=4, column=1, padx=5, pady=5)

        self.flip_speech_btn = tk.Button(root, text="Flip Speech Order", command=lambda: self.flip_order("speech"))
        self.flip_speech_btn.grid(row=5, column=0, padx=5, pady=5)

        self.flip_question_btn = tk.Button(root, text="Flip Question Order", command=lambda: self.flip_order("question"))
        self.flip_question_btn.grid(row=5, column=1, padx=5, pady=5)

        self.rand_speech_btn = tk.Button(root, text="Randomize Speech Order", command=lambda: self.randomize_order("speech"))
        self.rand_speech_btn.grid(row=6, column=0, padx=5, pady=5)

        self.rand_question_btn = tk.Button(root, text="Randomize Question Order", command=lambda: self.randomize_order("question"))
        self.rand_question_btn.grid(row=6, column=1, padx=5, pady=5)

        self.undo_button = tk.Button(root, text="Undo", command=self.undo_action)
        self.undo_button.grid(row=7, column=0, padx=5, pady=5)

        self.stopwatch_button = tk.Button(root, text="Stopwatch", command=self.open_stopwatch)
        self.stopwatch_button.grid(row=7, column=1, padx=5, pady=5)

        self.log_listbox = tk.Listbox(root, width=70, height=10)
        self.log_listbox.grid(row=8, column=0, columnspan=4, padx=5, pady=5)

    # --- Core Functions ---
    def add_speaker(self):
        name = self.name_entry.get().strip()
        if name and name not in self.speakers:
            spk = Speaker(name)
            self.speakers[name] = spk
            self.speech_order.append(name)
            self.question_order.append(name)
            self.refresh_lists()
        else:
            messagebox.showerror("Error", "Invalid or duplicate name.")

    def remove_speaker(self):
        selected = self.speech_listbox.curselection()
        for i in selected[::-1]:
            name = self.speech_listbox.get(i).split(" | ")[0]
            del self.speakers[name]
            if name in self.speech_order: self.speech_order.remove(name)
            if name in self.question_order: self.question_order.remove(name)
        self.refresh_lists()

    def record_speech(self):
        selected = self.speech_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "No speaker selected.")
            return
        for i in selected:
            name = self.speech_listbox.get(i).split(" | ")[0]
            self.speakers[name].record_speech()
            self.log_action("speech", name)
        self.refresh_lists()

    def record_question(self):
        selected = self.question_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "No speaker selected.")
            return
        for i in selected:
            name = self.question_listbox.get(i).split(" | ")[0]
            self.speakers[name].record_question()
            self.log_action("question", name)
        self.refresh_lists()

    def calculate_priority(self, mode):
        order = self.speech_order if mode == "speech" else self.question_order
        listbox = self.speech_listbox if mode == "speech" else self.question_listbox
        selected = listbox.curselection()
        if not selected:
            messagebox.showerror("Error", f"No {mode} speakers selected.")
            return

        candidates = []
        for i in selected:
            name = listbox.get(i).split(" | ")[0]
            spk = self.speakers[name]
            metric = spk.speeches if mode == "speech" else spk.questions
            last_time = spk.last_spoke if mode == "speech" else spk.last_asked
            candidates.append((spk, metric, last_time))

        candidates.sort(key=lambda x: (x[1], x[2]))
        chosen = candidates[0][0]
        messagebox.showinfo("Priority Speaker", f"{mode.capitalize()} priority: {chosen.name}")

    def flip_order(self, mode):
        if mode == "speech":
            self.speech_order.reverse()
        else:
            self.question_order.reverse()
        self.refresh_lists()

    def randomize_order(self, mode):
        if mode == "speech":
            random.shuffle(self.speech_order)
        else:
            random.shuffle(self.question_order)
        self.refresh_lists()

    def refresh_lists(self):
        self.speech_listbox.delete(0, tk.END)
        for name in self.speech_order:
            spk = self.speakers[name]
            last = time.strftime('%H:%M:%S', time.localtime(spk.last_spoke)) if spk.last_spoke else "Never"
            self.speech_listbox.insert(tk.END, f"{spk.name} | Speeches: {spk.speeches} | Last: {last}")

        self.question_listbox.delete(0, tk.END)
        for name in self.question_order:
            spk = self.speakers[name]
            last = time.strftime('%H:%M:%S', time.localtime(spk.last_asked)) if spk.last_asked else "Never"
            self.question_listbox.insert(tk.END, f"{spk.name} | Questions: {spk.questions} | Last: {last}")

    # --- Logging & Undo ---
    def log_action(self, action_type, name):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        entry = f"[{timestamp}] {name} gave a {action_type}"
        self.log.append((action_type, name))
        self.log_listbox.insert(tk.END, entry)

    def undo_action(self):
        if not self.log:
            messagebox.showerror("Error", "Nothing to undo.")
            return
        last_action, name = self.log.pop()
        spk = self.speakers[name]
        if last_action == "speech":
            spk.undo_speech()
        elif last_action == "question":
            spk.undo_question()

        self.log_listbox.delete(tk.END)
        self.refresh_lists()

    # --- Stopwatch ---
    def open_stopwatch(self):
        StopwatchWindow(self.root)


class StopwatchWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Stopwatch")

        self.running = False
        self.start_time = None
        self.elapsed = 0
        self.alerts = [(30, "Question Limit"), (180, "Speech Limit")]  # default alerts
        self.triggered = set()

        self.time_label = tk.Label(self.window, text="00:00", font=("Helvetica", 24))
        self.time_label.pack(pady=10)

        self.start_btn = tk.Button(self.window, text="Start", command=self.start)
        self.start_btn.pack(side=tk.LEFT, padx=5, pady=5)

        self.stop_btn = tk.Button(self.window, text="Stop", command=self.stop)
        self.stop_btn.pack(side=tk.LEFT, padx=5, pady=5)

        self.reset_btn = tk.Button(self.window, text="Reset", command=self.reset)
        self.reset_btn.pack(side=tk.LEFT, padx=5, pady=5)

        self.add_alert_btn = tk.Button(self.window, text="Add Alert", command=self.add_alert)
        self.add_alert_btn.pack(side=tk.LEFT, padx=5, pady=5)

        self.update_clock()

    def start(self):
        if not self.running:
            self.start_time = time.time() - self.elapsed
            self.running = True

    def stop(self):
        if self.running:
            self.elapsed = time.time() - self.start_time
            self.running = False

    def reset(self):
        self.running = False
        self.start_time = None
        self.elapsed = 0
        self.triggered.clear()
        self.time_label.config(text="00:00")

    def add_alert(self):
        seconds = simpledialog.askinteger("Add Alert", "Enter time in seconds for alert:")
        if seconds:
            label = simpledialog.askstring("Label", "Enter label for alert:") or f"Alert at {seconds}s"
            self.alerts.append((seconds, label))
            messagebox.showinfo("Alert Added", f"Will alert at {seconds} seconds ({label}).")

    def update_clock(self):
        if self.running:
            self.elapsed = time.time() - self.start_time
            minutes = int(self.elapsed // 60)
            seconds = int(self.elapsed % 60)
            self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")

            for t, label in self.alerts:
                if int(self.elapsed) >= t and t not in self.triggered:
                    self.triggered.add(t)
                    messagebox.showinfo("Alert", f"{label} reached!")

        self.window.after(500, self.update_clock)


# --- Run App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = CongressPOApp(root)
    root.mainloop()
