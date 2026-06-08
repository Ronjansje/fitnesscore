import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
import time

DATA_FILE = "fitness_ultra_data.json"

class FitnessUltraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AuraFit Ultra: AI Workout, Progress & Leaderboard")
        self.root.geometry("650x800")
        self.root.configure(bg="#1e1e2e")

        # Kleurenpalet
        self.bg_color = "#1e1e2e"
        self.card_color = "#252538"
        self.text_color = "#cdd6f4"
        self.accent_color = "#a6e3a1" 
        self.blue_color = "#89b4fa"
        self.pink_color = "#f5c2e7"

        # Timer variabelen
        self.timer_running = False
        self.time_left = 60

        # Data laden en streak-verval controleren
        self.load_user_data()
        self.check_streak_expiry()

        # Notebook (Tabbladen structuur)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.card_color, foreground=self.text_color, font=("Helvetica", 10, "bold"), padding=8)
        style.map("TNotebook.Tab", background=[("selected", self.blue_color)], foreground=[("selected", "#11111b")])

        # Tabbladen aanmaken
        self.tab_profile = tk.Frame(self.notebook, bg=self.bg_color)
        self.tab_workout = tk.Frame(self.notebook, bg=self.bg_color)
        self.tab_progress = tk.Frame(self.notebook, bg=self.bg_color)
        self.tab_leaderboard = tk.Frame(self.notebook, bg=self.bg_color)

        self.notebook.add(self.tab_profile, text=" 👤 Profiel ")
        self.notebook.add(self.tab_workout, text=" 💪 Training ")
        self.notebook.add(self.tab_progress, text=" 📈 Voortgang ")
        self.notebook.add(self.tab_leaderboard, text=" 🌍 Ranglijst ")

        # Bouw de schermen
        self.build_profile_tab()
        self.build_workout_tab()
        self.build_progress_tab()
        self.build_leaderboard_tab()

    # --- DATA & STREAK MANAGEMENT ---
    def load_user_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                self.user_data = json.load(f)
            if "history" not in self.user_data:
                self.user_data["history"] = []
        else:
            self.user_data = {
                "age": 25, "weight": 75, "height": 180, "freq": "3-4 keer",
                "push_ups": 20, "pull_ups": 5, "sit_ups": 25, "pistol_squats": 2,
                "streak": 0, "last_completed": "", "timestamp": 0.0,
                "history": [] 
            }

    def save_user_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.user_data, f, indent=4)

    def check_streak_expiry(self):
        """Reset de streak naar 0 als er meer dan 24 uur (86400 seconden) voorbij zijn sinds de laatste training."""
        if self.user_data["timestamp"] > 0:
            now = time.time()
            seconds_passed = now - self.user_data["timestamp"]
            if seconds_passed > 86400:
                self.user_data["streak"] = 0
                self.save_user_data()

    # --- TAB 1: PROFIEL ---
    def build_profile_tab(self):
        title = tk.Label(self.tab_profile, text="Jouw Fitness Profiel", font=("Helvetica", 16, "bold"), bg=self.bg_color, fg=self.pink_color)
        title.pack(pady=15)

        form_frame = tk.Frame(self.tab_profile, bg=self.card_color, padding=15)
        form_frame.pack(fill="x", padx=30, pady=10)

        self.entries = {}
        fields = [
            ("Leeftijd (jaar):", "age"), ("Gewicht (kg):", "weight"), ("Lengte (cm):", "height"),
            ("Max Push-ups:", "push_ups"), ("Max Pull-ups:", "pull_ups"),
            ("Max Sit-ups:", "sit_ups"), ("Max Pistol Squats:", "pistol_squats")
        ]

        for label_text, key in fields:
            row = tk.Frame(form_frame, bg=self.card_color)
            row.pack(fill="x", pady=4)
            lbl = tk.Label(row, text=label_text, font=("Helvetica", 11), bg=self.card_color, fg=self.text_color, width=18, anchor="w")
            lbl.pack(side=tk.LEFT)
            ent = tk.Entry(row, font=("Helvetica", 11), bg=self.bg_color, fg=self.text_color, bd=1, insertbackground="white")
            ent.insert(0, str(self.user_data[key]))
            ent.pack(side=tk.RIGHT, expand=True, fill="x")
            self.entries[key] = ent

        row = tk.Frame(form_frame, bg=self.card_color)
        row.pack(fill="x", pady=6)
        lbl = tk.Label(row, text="Sportfrequentie:", font=("Helvetica", 11), bg=self.card_color, fg=self.text_color, width=18, anchor="w")
        lbl.pack(side=tk.LEFT)
        self.freq_combo = ttk.Combobox(row, values=["1-2 keer", "3-4 keer", "5+ keer"], state="readonly", font=("Helvetica", 10))
        self.freq_combo.set(self.user_data["freq"])
        self.freq_combo.pack(side=tk.RIGHT, expand=True, fill="x")

        self.streak_lbl = tk.Label(self.tab_profile, text=f"🔥 Huidige Streak: {self.user_data['streak']} Dagen", font=("Helvetica", 14, "bold"), bg=self.bg_color, fg=self.accent_color)
        self.streak_lbl.pack(pady=15)

        save_btn = tk.Button(self.tab_profile, text="Gegevens Opslaan & Berekenen", font=("Helvetica", 12, "bold"), bg=self.blue_color, fg="#11111b", bd=0, padding=6, command=self.update_profile)
        save_btn.pack(fill="x", padx=30, pady=10)

    def calculate_score(self):
        return int((self.user_data["push_ups"] * 1) + (self.user_data["pull_ups"] * 4) + (self.user_data["sit_ups"] * 0.5) + (self.user_data["pistol_squats"] * 5))

    def update_profile(self):
        try:
            for key in self.entries:
                self.user_data[key] = int(self.entries[key].get())
            self.user_data["freq"] = self.freq_combo.get()
            
            current_score = self.calculate_score()
            today_str = time.strftime("%d-%m")
            
            # Verwijder oude meting van vandaag om duplicaten te voorkomen
            self.user_data["history"] = [h for h in self.user_data["history"] if h[0] != today_str]
            self.user_data["history"].append((today_str, current_score))
            
            if len(self.user_data["history"]) > 7:
                self.user_data["history"].pop(0)

            self.save_user_data()
            messagebox.showinfo("Succes", "Gegevens succesvol bijgewerkt en opgeslagen!")
            
            self.generate_workout_logic()
            self.draw_chart()
            self.update_leaderboard_logic()
        except ValueError:
            messagebox.showerror("Fout", "Vul overal geldige getallen in!")

    # --- TAB 2: TRAINING ---
    def build_workout_tab(self):
        top_bar = tk.Frame(self.tab_workout, bg=self.card_color, padding=10)
        top_bar.pack(fill="x", padx=15, pady=10)

        self.timer_lbl = tk.Label(top_bar, text="⏱️ Rusttimer: 01:00", font=("Helvetica", 12, "bold"), bg=self.card_color, fg=self.text_color)
        self.timer_lbl.pack(side=tk.LEFT, padx=10)

        self.time_combo = ttk.Combobox(top_bar, values=["60 seconden", "90 seconden", "120 seconden"], state="readonly", width=12, font=("Helvetica", 10))
        self.time_combo.set("60 seconden")
        self.time_combo.pack(side=tk.LEFT, padx=5)

        timer_btn = tk.Button(top_bar, text="Start Rust", font=("Helvetica", 10, "bold"), bg=self.blue_color, fg="#11111b", bd=0, padx=8, command=self.toggle_timer)
        timer_btn.pack(side=tk.LEFT, padx=5)

        self.workout_text = tk.Text(self.tab_workout, font=("Courier New", 11), bg="#181825", fg=self.text_color, wrap=tk.WORD, bd=0)
        self.workout_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        complete_btn = tk.Button(self.tab_workout, text="✅ Training van Vandaag Voltooid!", font=("Helvetica", 13, "bold"), bg=self.accent_color, fg="#11111b", bd=0, padding=10, command=self.complete_workout)
        complete_btn.pack(fill="x", padx=15, pady=15)

        self.generate_workout_logic()

    def generate_workout_logic(self):
        intensity = 1.0
        if self.user_data["age"] > 45: intensity -= 0.15
        if self.user_data["age"] < 18: intensity -= 0.05
        if self.user_data["freq"] == "1-2 keer": intensity -= 0.1
        elif self.user_data["freq"] == "5+ keer": intensity += 0.15

        sets = 4 if self.user_data["freq"] in ["3-4 keer", "5+ keer"] else 3
        
        push = max(1, int(self.user_data["push_ups"] * 0.7 * intensity))
        pull = max(1, int(self.user_data["pull_ups"] * 0.6 * intensity))
        sit = max(1, int(self.user_data["sit_ups"] * 0.75 * intensity))
        pistol = max(1, int(self.user_data["pistol_squats"] * 0.65 * intensity))

        schedule = {
            "Maandag (Duwen / Push)": [f"Regular Push-ups: {sets}x{push} herhalingen", f"Diamond Push-ups: {sets}x{max(1, int(push*0.7))} herhalingen", "Bench Dips: 3x12 herhalingen"],
            "Dinsdag (Trekken / Pull)": [f"Standard Pull-ups: {sets}x{pull} herhalingen", f"Inverted Rows: {sets}x{max(1, int(pull*1.5))} herhalingen", "Bodyweight Curls: 3x10 herhalingen"],
            "Woensdag (Core / Buik)": [f"Standard Sit-ups: {sets}x{sit} herhalingen", f"Plank: 3 sets van {max(30, int(sit*2.5))} sec", "Leg Raises: 3x12 herhalingen"],
            "Donderdag (Leg Day / Benen)": [f"Pistol Squats: {sets}x{pistol} herhalingen (p.b.)", f"Bulgarian Split Squats: {sets}x{max(5, int(pistol*1.5))} herhalingen", "Regular Squats: 4x20 herhalingen"],
            "Vrijdag (Volledig Lichaam)": [f"Push-ups: 3x{int(push*0.8)}", f"Pull-ups / Rows: 3x{max(1, pull)}", f"Plank: 3x45 sec"],
            "Zaterdag & Zondag": ["Actief herstel & Rustdagen!", "Spieren groeien tijdens rust! Eet goed en slaap voldoende."]
        }

        self.workout_text.delete(1.0, tk.END)
        self.workout_text.insert(tk.END, "--- JOUW PERSOONLIJKE LOGBOEK ---\n\n")
for dag, oefeningen in schedule.items():self.workout_text.insert(tk.END, f"■ {dag}\n")for o in oefeningen:self.workout_text.insert(tk.END, f"  - {o}\n")self.workout_text.insert(tk.END, "\n")def toggle_timer(self):if not self.timer_running:selected_time = self.time_combo.get()self.time_left = int(selected_time.split()[0])self.timer_running = Trueself.run_timer()def run_timer(self):if self.timer_running and self.time_left > 0:mins, secs = divmod(self.time_left, 60)self.timer_lbl.config(text=f"⏱️ Rusttimer: {mins:02d}:{secs:02d}", fg=self.pink_color)self.time_left -= 1self.root.after(1000, self.run_timer)elif self.time_left == 0:self.timer_running = Falseself.timer_lbl.config(text="⏱️ Rusttimer: Klaar!", fg=self.accent_color)messagebox.showinfo("Timer", "Rusttijd voorbij! Aan de slag met je volgende set! 🔥")def complete_workout(self):today = time.strftime("%Y-%m-%d")if self.user_data["last_completed"] == today:messagebox.showwarning("Al gedaan", "Je hebt de training van vandaag al afgevinkt!")returnself.user_data["streak"] += 1self.user_data["last_completed"] = todayself.user_data["timestamp"] = time.time()self.save_user_data()self.streak_lbl.config(text=f"🔥 Huidige Streak: {self.user_data['streak']} Dagen")messagebox.showinfo("Top werk!", f"Training opgeslagen! Je streak is nu {self.user_data['streak']} dagen.")# --- TAB 3: VOORTGANG ---def build_progress_tab(self):title = tk.Label(self.tab_progress, text="Jouw Groei & Voortgang", font=("Helvetica", 16, "bold"), bg=self.bg_color, fg=self.pink_color)title.pack(pady=10)lbl = tk.Label(self.tab_progress, text="Grafiek: Totale Fitness Punten Historie", font=("Helvetica", 11), bg=self.bg_color, fg=self.text_color)lbl.pack(pady=5)self.canvas = tk.Canvas(self.tab_progress, width=500, height=300, bg=self.card_color, highlightthickness=0)self.canvas.pack(pady=10, padx=20)notice_lbl = tk.Label(self.tab_progress, text="Tip: Druk in het Profiel-tabblad op 'Opslaan' om een\nnieuw meetpunt aan je grafiek toe te voegen!", font=("Helvetica", 10, "italic"), bg=self.bg_color, fg=self.text_color)notice_lbl.pack(pady=15)self.draw_chart()def draw_chart(self):self.canvas.delete("all")history = self.user_data.get("history", [])if len(history) < 2:self.canvas.create_text(250, 150, text="Onvoldoende data. Sla je gegevens op verschillende\ndagen op om de lijn-grafiek te bekijken!", fill=self.text_color, font=("Helvetica", 10), justify="center")returnmargin_left = 50margin_bottom = 40width = 450height = 250self.canvas.create_line(margin_left, height, width, height, fill=self.text_color, width=2)self.canvas.create_line(margin_left, 20, margin_left, height, fill=self.text_color, width=2)scores = [h[1] for h in history]min_score = min(scores) - 5 if min(scores) > 5 else 0max_score = max(scores) + 5score_range = max_score - min_scoreif score_range == 0: score_range = 1x_step = (width - margin_left) / (len(history) - 1)points = []for i, (date_str, score) in enumerate(history):x = margin_left + (i * x_step)y = height - ((score - min_score) / score_range * (height - 40))points.append((x, y))self.canvas.create_text(x, height + 15, text=date_str, fill=self.text_color, font=("Helvetica", 8))self.canvas.create_text(x, y - 12, text=str(score), fill=self.accent_color, font=("Helvetica", 8, "bold"))for i in range(len(points) - 1):self.canvas.create_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], fill=self.blue_color, width=3)self.canvas.create_oval(points[i][0]-4, points[i][1]-4, points[i][0]+4, points[i][1]+4, fill=self.pink_color, outline=self.pink_color)self.canvas.create_oval(points[-1][0]-4, points[-1][1]-4, points[-1][0]+4, points[-1][1]+4, fill=self.pink_color, outline=self.pink_color)# --- TAB 4: RANGLIJST ---def build_leaderboard_tab(self):title = tk.Label(self.tab_leaderboard, text="🌍 Wereldwijde Calisthenics Ranglijst", font=("Helvetica", 16, "bold"), bg=self.bg_color, fg=self.blue_color)title.pack(pady=15)self.tree = ttk.Treeview(self.tab_leaderboard, columns=("Rank", "Naam", "Score", "Niveau"), show="headings", height=8)self.tree.heading("Rank", text="Rank")self.tree.heading("Naam", text="Gebruiker")self.tree.heading("Score", text="Fitness Punten")self.tree.heading("Niveau", text="Wereld Niveau")self.tree.column("Rank", width=60, anchor="center")self.tree.column("Naam", width=150, anchor="w")self.tree.column("Score", width=100, anchor="center")self.tree.column("Niveau", width=140, anchor="center")self.tree.pack(pady=20, padx=20, fill="x")self.feedback_lbl = tk.Label(self.tab_leaderboard, text="", font=("Helvetica", 11, "bold"), bg=self.card_color, fg=self.text_color, padding=15)self.feedback_lbl.pack(fill="x", padx=30, pady=10)self.update_leaderboard_logic()def update_leaderboard_logic(self):score = self.calculate_score()if score < 30: user_tier = "Beginner 🥉"elif score < 75: user_tier = "Intermediate 🥈"elif score < 140: user_tier = "Advanced 🥇"else: user_tier = "Elite-Atleet 🏆"global_users = [(1, "Alexei (Rusland)", 195, "Elite-Atleet 🏆"),(2, "Chris Heria (USA)", 180, "Elite-Atleet 🏆"),(3, "Sven (Duitsland)", 125, "Advanced 🥇"),(4, "Jij (Huidige Stats)", score, user_tier),(5, "Chen (China)", 65, "Intermediate 🥈"),(6, "Mo (Marokko)", 42, "Intermediate 🥈"),(7, "Emma (Nederland)", 25, "Beginner 🥉")]global_users.sort(key=lambda x: x[2], reverse=True)for item in self.tree.get_children():self.tree.delete(item)for idx, user in enumerate(global_users, 1):tag = "me" if user[1] == "Jij (Huidige Stats)" else "other"self.tree.insert("", tk.END, values=(idx, user[1], user[2], user[3]), tags=(tag,))self.tree.tag_configure("me", background="#313244", foreground=self.accent_color)self.feedback_lbl.config(text=f"Jouw Wereldwijde Score: {score} Punten  |  Niveau: {user_tier}\n"f"Verhoog je Pull-ups of Pistol Squats voor de snelste stijging!")
