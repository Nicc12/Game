import tkinter as tk
from tkinter import messagebox, ttk
import random
import json
import os

class MathAdventure:
    def __init__(self, root):
        self.root = root
        self.root.title("Math Adventure")
        self.root.geometry("550x850") 
        self.root.configure(bg="#2c3e50")

        # --- Default Stats (Will be overwritten if a save exists) ---
        self.points = 0
        self.solved_today = 0
        self.health = 5 
        self.goal_reached = False
        self.current_ans = 0
        self.current_mode = "addition"
        self.inventory = [] 
        self.equipped = {"Head": None, "Eyes": None, "Body": None, "Hand": None}
        
        # Static Item Database
        self.item_db = {
            "Steel Sword": [500, "Hand"], "Iron Dagger": [120, "Hand"],
            "Hard Hat": [150, "Head"], "Amulet of Points": [1000, "Head"],
            "Safety Glasses": [80, "Eyes"], "Reflective Vest": [200, "Body"],
            "Leather Armor": [450, "Body"], "Sweet Roll": [20, "Consumable"],
            "Health Potion": [200, "Consumable"]
        }

        # --- LOAD DATA FIRST ---
        self.load_data()

        # --- Top Header (Progress & Health) ---
        stat_frame = tk.Frame(root, bg="#2c3e50")
        stat_frame.pack(pady=10, fill="x")

        prog_container = tk.Frame(stat_frame, bg="#2c3e50")
        prog_container.pack(side=tk.LEFT, padx=20)
        self.goal_label = tk.Label(prog_container, text=f"Goal: {self.solved_today}/15", font=("Arial", 10, "bold"), fg="#bdc3c7", bg="#2c3e50")
        self.goal_label.pack()

        style = ttk.Style()
        style.theme_use('default')
        style.configure("TProgressbar", thickness=15, background="#2ecc71")
        self.progress = ttk.Progressbar(prog_container, orient="horizontal", length=200, mode="determinate", maximum=15, style="TProgressbar")
        self.progress['value'] = self.solved_today
        self.progress.pack()

        health_container = tk.Frame(stat_frame, bg="#2c3e50")
        health_container.pack(side=tk.RIGHT, padx=20)
        tk.Label(health_container, text="HEALTH", font=("Arial", 10, "bold"), fg="#e74c3c", bg="#2c3e50").pack()
        self.health_label = tk.Label(health_container, text="", font=("Arial", 18), fg="#e74c3c", bg="#2c3e50")
        self.health_label.pack()
        self.update_health_display()

        # --- Main UI ---
        self.pts_label = tk.Label(root, text=f"Points: {self.points}", font=("Arial", 22, "bold"), fg="#f1c40f", bg="#2c3e50")
        self.pts_label.pack(pady=10)

        self.prob_label = tk.Label(root, text="Select a Region", font=("Georgia", 32), fg="#ecf0f1", bg="#2c3e50")
        self.prob_label.pack(pady=30)

        self.entry = tk.Entry(root, font=("Arial", 28), justify='center')
        self.entry.pack(pady=10)
        self.entry.bind('<Return>', lambda e: self.check_answer())

        # Mode Buttons
        btn_frame = tk.Frame(root, bg="#2c3e50")
        btn_frame.pack(pady=20)
        for mode in ["Addition", "Subtraction", "Multiplication", "Division"]:
            tk.Button(btn_frame, text=mode.upper(), width=15, command=lambda m=mode.lower(): self.new_problem(m)).pack(pady=2)

        tk.Button(root, text="RANDOM", font=("Arial", 12, "bold"), bg="#34495e", fg="white", width=20, 
                  command=lambda: self.new_problem("random")).pack(pady=5)
        
        tk.Button(root, text="ADVANCED", font=("Arial", 12, "bold"), bg="#c0392b", fg="white", width=20, 
                  command=lambda: self.new_problem("advanced")).pack(pady=5)

        # Bottom Menu
        menu_frame = tk.Frame(root, bg="#2c3e50")
        menu_frame.pack(side=tk.BOTTOM, pady=40)
        tk.Button(menu_frame, text="SHOP", width=12, height=2, command=self.open_shop).pack(side=tk.LEFT, padx=5)
        tk.Button(menu_frame, text="INVENTORY", width=12, height=2, command=self.open_inventory).pack(side=tk.LEFT, padx=5)
        tk.Button(menu_frame, text="SAVE", width=12, height=2, bg="#27ae60", fg="white", command=self.save_data).pack(side=tk.LEFT, padx=5)

    # --- Persistance Logic ---
    def save_data(self, quiet=False):
        data = {
            "points": self.points,
            "health": self.health,
            "inventory": self.inventory,
            "equipped": self.equipped,
            "solved_today": self.solved_today,
            "goal_reached": self.goal_reached
        }
        with open("savefile.json", "w") as f:
            json.dump(data, f)
        if not quiet:
            messagebox.showinfo("Save System", "Progress Saved!")

    def load_data(self):
        if os.path.exists("savefile.json"):
            try:
                with open("savefile.json", "r") as f:
                    data = json.load(f)
                    self.points = data.get("points", 0)
                    self.health = data.get("health", 5)
                    self.inventory = data.get("inventory", [])
                    self.equipped = data.get("equipped", self.equipped)
                    self.solved_today = data.get("solved_today", 0)
                    self.goal_reached = data.get("goal_reached", False)
            except:
                pass

    # --- Gameplay Logic ---
    def new_problem(self, mode):
        self.current_mode = mode
        if mode == "advanced":
            actual = random.choice(["addition", "subtraction", "multiplication", "division"])
            n1, n2 = random.randint(10, 100), random.randint(10, 100)
        else:
            actual = mode if mode != "random" else random.choice(["addition", "subtraction", "multiplication", "division"])
            n1, n2 = random.randint(2, 20), random.randint(2, 20)
        
        if actual == "addition": self.current_ans = n1 + n2; op = "+"
        elif actual == "multiplication": self.current_ans = n1 * n2; op = "×"
        elif actual == "subtraction": n1, n2 = max(n1, n2), min(n1, n2); self.current_ans = n1 - n2; op = "-"
        elif actual == "division":
            if mode == "advanced": n1 = random.randint(50, 1000); n2 = random.randint(2, 50)
            self.current_ans = round(n1 / n2); op = "÷"
        
        display_text = f"{n1} {op} {n2}"
        if actual == "division" and mode == "advanced": display_text += "\n(Round Ans)"
        self.prob_label.config(text=display_text)
        self.entry.delete(0, tk.END); self.entry.focus()

    def check_answer(self):
        try:
            if int(self.entry.get()) == self.current_ans:
                self.points += 25 if self.current_mode == "advanced" else 10
                if not self.goal_reached:
                    self.solved_today += 1
                    self.progress['value'] = self.solved_today
                    self.goal_label.config(text=f"Goal: {self.solved_today}/15")
                    if self.solved_today == 15:
                        self.points += 100; self.goal_reached = True
                        self.goal_label.config(text="GOAL MET! (+100)", fg="#2ecc71")
            else:
                if self.health > 0: self.health -= 1
                else: self.points = max(0, self.points - 50)
                self.update_health_display()
            
            self.pts_label.config(text=f"Points: {self.points}")
            self.save_data(quiet=True) # Auto-save on every answer
            self.new_problem(self.current_mode)
        except: self.entry.delete(0, tk.END)

    def update_health_display(self):
        display = ("❤️" * self.health) + ("🖤" * (5 - self.health))
        self.health_label.config(text=display, fg="#95a5a6" if self.health == 0 else "#e74c3c")

    # --- Inventory, Shop, & Avatar ---
    def open_inventory(self):
        inv_win = tk.Toplevel(self.root)
        inv_win.title("Character Profile")
        inv_win.geometry("450x650")
        inv_win.configure(bg="#34495e")
        canvas = tk.Canvas(inv_win, width=200, height=250, bg="#2c3e50", highlightthickness=0)
        canvas.pack(pady=20); self.draw_avatar_on_canvas(canvas)
        item_frame = tk.Frame(inv_win, bg="#34495e")
        item_frame.pack(fill="both", expand=True, padx=20)
        for i, item in enumerate(self.inventory):
            f = tk.Frame(item_frame, bg="#34495e"); f.pack(fill="x", pady=2)
            tk.Label(f, text=item, fg="white", bg="#34495e", width=15, anchor="w").pack(side=tk.LEFT)
            slot = self.item_db[item][1]
            if slot == "Consumable":
                tk.Button(f, text="Use", command=lambda n=item, idx=i: self.use_item(n, idx, inv_win)).pack(side=tk.LEFT, padx=5)
            else:
                btn_txt = "Unequip" if self.equipped[slot] == item else "Equip"
                tk.Button(f, text=btn_txt, command=lambda n=item, s=slot: self.toggle_equip(n, s, inv_win)).pack(side=tk.LEFT, padx=5)
            tk.Button(f, text="Sell", command=lambda idx=i: self.sell(idx, inv_win)).pack(side=tk.RIGHT)

    def use_item(self, name, idx, window):
        if name == "Health Potion":
            self.health = 5; self.update_health_display(); self.inventory.pop(idx)
        window.destroy(); self.save_data(quiet=True); self.open_inventory()

    def draw_avatar_on_canvas(self, canvas):
        cx, cy = 100, 100
        canvas.create_rectangle(cx-20, cy-40, cx+20, cy, fill="#ffdbac", outline="#e0ac69") 
        canvas.create_rectangle(cx-25, cy, cx+25, cy+70, fill="#3498db", outline="#2980b9") 
        canvas.create_rectangle(cx-25, cy+70, cx-5, cy+100, fill="#2c3e50")
        canvas.create_rectangle(cx+5, cy+70, cx+25, cy+100, fill="#2c3e50")
        if self.equipped["Body"]:
            color = "#f39c12" if self.equipped["Body"] == "Reflective Vest" else "#4b2c20"
            canvas.create_rectangle(cx-25, cy, cx+25, cy+70, fill=color, outline="black")
        if self.equipped["Head"] == "Hard Hat":
            canvas.create_rectangle(cx-25, cy-45, cx+25, cy-35, fill="yellow")
            canvas.create_arc(cx-22, cy-60, cx+22, cy-30, start=0, extent=180, fill="yellow")
        elif self.equipped["Head"] == "Amulet of Points":
            canvas.create_oval(cx-10, cy+10, cx+10, cy+30, outline="#f1c40f", width=3)
        if self.equipped["Eyes"] == "Safety Glasses":
            canvas.create_line(cx-20, cy-25, cx+20, cy-25, fill="#81ecec", width=4)
        if self.equipped["Hand"]:
            item = self.equipped["Hand"]
            color = "silver" if "Iron" in item or "Steel" in item else "brown"
            canvas.create_line(cx+25, cy+20, cx+55, cy-10, fill=color, width=6)

    def toggle_equip(self, name, slot, window):
        self.equipped[slot] = None if self.equipped[slot] == name else name
        window.destroy(); self.save_data(quiet=True); self.open_inventory()

    def open_shop(self):
        shop = tk.Toplevel(self.root)
        shop.title("Shop")
        for name, data in self.item_db.items():
            tk.Button(shop, text=f"{name} ({data[0]} Points)", width=35,
                      command=lambda n=name, p=data[0]: self.buy(n, p)).pack(pady=2)

    def buy(self, name, price):
        if self.points >= price:
            self.points -= price; self.inventory.append(name)
            self.pts_label.config(text=f"Points: {self.points}")
            self.save_data(quiet=True)
        else: messagebox.showwarning("Shop", "Not enough points!")

    def sell(self, idx, window):
        item = self.inventory.pop(idx)
        for s, v in self.equipped.items():
            if v == item: self.equipped[s] = None
        self.points += int(self.item_db[item][0] * 0.6)
        self.pts_label.config(text=f"Points: {self.points}")
        window.destroy(); self.save_data(quiet=True); self.open_inventory()

if __name__ == "__main__":
    root = tk.Tk()
    app = MathAdventure(root)
    root.mainloop()