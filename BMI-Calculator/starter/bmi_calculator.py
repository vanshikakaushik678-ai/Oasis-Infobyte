
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ---------------- DATABASE ----------------

DB_NAME = "bmi_records.db"


def initialize_database():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bmi_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                weight REAL NOT NULL,
                height REAL NOT NULL,
                bmi REAL NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            f"Could not initialize database:\n{error}"
        )
        raise


# ---------------- BMI LOGIC ----------------

def calculate_bmi(weight, height):
    return weight / (height ** 2)


def get_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


# ---------------- MAIN APPLICATION ----------------

class BMICalculator:

    def __init__(self, root):
        self.root = root

        self.root.title("BMI Tracker | Health Dashboard")
        self.root.geometry("1100x760")
        self.root.minsize(900, 650)
        self.root.configure(bg="#101827")

        self.bg = "#101827"
        self.card = "#1C293B"
        self.accent = "#8B5CF6"
        self.white = "#F8FAFC"
        self.muted = "#94A3B8"

        self.create_styles()
        self.create_ui()
        self.load_history()

    # ---------------- STYLES ----------------

    def create_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=self.card,
            foreground=self.white,
            fieldbackground=self.card,
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#334155",
            foreground=self.white,
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", self.accent)]
        )

    # ---------------- UI ----------------

    def create_ui(self):

        header = tk.Frame(self.root, bg=self.bg)
        header.pack(fill="x", padx=35, pady=(25, 15))

        tk.Label(
            header,
            text="BMI TRACKER",
            font=("Segoe UI", 25, "bold"),
            fg=self.white,
            bg=self.bg
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Your personal health measurement dashboard",
            font=("Segoe UI", 11),
            fg=self.muted,
            bg=self.bg
        ).pack(anchor="w", pady=(5, 0))

        # Main content
        content = tk.Frame(self.root, bg=self.bg)
        content.pack(fill="both", expand=True, padx=35, pady=10)

        # Left input panel
        left = tk.Frame(content, bg=self.card, padx=25, pady=25)
        left.pack(side="left", fill="y", padx=(0, 18))

        tk.Label(
            left,
            text="Calculate BMI",
            font=("Segoe UI", 18, "bold"),
            fg=self.white,
            bg=self.card
        ).pack(anchor="w", pady=(0, 20))

        self.name_entry = self.create_input(
            left, "User Name", "Enter your name"
        )

        self.weight_entry = self.create_input(
            left, "Weight (kg)", "Example: 60"
        )

        self.height_entry = self.create_input(
            left, "Height (meters)", "Example: 1.65"
        )

        self.create_button(
            left, "Calculate BMI", self.calculate,
            self.accent
        )

        self.create_button(
            left, "Clear Fields", self.clear_fields,
            "#334155"
        )

        # Result panel
        result_frame = tk.Frame(
            left, bg="#26354B", padx=18, pady=18
        )
        result_frame.pack(fill="x", pady=(25, 0))

        tk.Label(
            result_frame,
            text="YOUR BMI RESULT",
            font=("Segoe UI", 10, "bold"),
            fg=self.muted,
            bg="#26354B"
        ).pack()

        self.bmi_label = tk.Label(
            result_frame,
            text="--",
            font=("Segoe UI", 32, "bold"),
            fg=self.white,
            bg="#26354B"
        )
        self.bmi_label.pack(pady=5)

        self.category_label = tk.Label(
            result_frame,
            text="Enter your details",
            font=("Segoe UI", 12, "bold"),
            fg=self.muted,
            bg="#26354B"
        )
        self.category_label.pack()

        # Right panel
        right = tk.Frame(content, bg=self.bg)
        right.pack(side="left", fill="both", expand=True)

        tk.Label(
            right,
            text="BMI History",
            font=("Segoe UI", 18, "bold"),
            fg=self.white,
            bg=self.bg
        ).pack(anchor="w", pady=(0, 15))

        table_frame = tk.Frame(right, bg=self.card)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "name", "weight", "height", "bmi",
            "category", "date"
        )

        self.history_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "name": "User",
            "weight": "Weight",
            "height": "Height",
            "bmi": "BMI",
            "category": "Category",
            "date": "Date"
        }

        widths = {
            "name": 90,
            "weight": 65,
            "height": 65,
            "bmi": 65,
            "category": 105,
            "date": 110
        }

        for col in columns:
            self.history_table.heading(
                col, text=headings[col]
            )
            self.history_table.column(
                col, width=widths[col], anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.history_table.yview
        )

        self.history_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.history_table.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        self.create_button(
            right,
            "View BMI Trend Graph",
            self.show_trend,
            self.accent
        )

        self.create_button(
            right,
            "Refresh History",
            self.load_history,
            "#334155"
        )

        footer = tk.Label(
            self.root,
            text="BMI Tracker  |  Python + Tkinter + SQLite + Matplotlib",
            font=("Segoe UI", 9),
            fg=self.muted,
            bg=self.bg
        )
        footer.pack(pady=15)

    # ---------------- INPUT WIDGETS ----------------

    def create_input(self, parent, label, placeholder):

        tk.Label(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            fg=self.white,
            bg=self.card
        ).pack(anchor="w", pady=(12, 5))

        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            bg="#334155",
            fg=self.white,
            insertbackground="white",
            relief="flat",
            width=28
        )

        entry.pack(ipady=10, fill="x")
        entry.insert(0, "")

        return entry

    def create_button(self, parent, text, command, color):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg="white",
            activebackground="#7C3AED",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=11
        )

        button.pack(fill="x", pady=(15, 0))

    # ---------------- CALCULATE BMI ----------------

    def calculate(self):

        name = self.name_entry.get().strip()

        try:
            weight = float(self.weight_entry.get())
            height = float(self.height_entry.get())

            if not name:
                messagebox.showwarning(
                    "Input Error",
                    "Please enter your name."
                )
                return

            if not math.isfinite(weight) or not math.isfinite(height):
                raise ValueError

            if weight <= 0 or height <= 0:
                messagebox.showwarning(
                    "Invalid Input",
                    "Weight and height must be positive."
                )
                return

            bmi = calculate_bmi(weight, height)
            category = get_category(bmi)

            self.bmi_label.config(
                text=f"{bmi:.2f}",
                fg=self.get_color(category)
            )

            self.category_label.config(
                text=category,
                fg=self.get_color(category)
            )

            self.save_record(
                name, weight, height, bmi, category
            )

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Please enter valid numeric values."
            )

    # ---------------- COLORS ----------------

    def get_color(self, category):

        colors = {
            "Underweight": "#38BDF8",
            "Normal": "#22C55E",
            "Overweight": "#F59E0B",
            "Obese": "#EF4444"
        }

        return colors.get(category, self.white)

    # ---------------- SAVE RECORD ----------------

    def save_record(
        self, name, weight, height, bmi, category
    ):

        try:
            conn = sqlite3.connect(DB_NAME)

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO bmi_records
                (username, weight, height, bmi, category, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name,
                weight,
                height,
                bmi,
                category,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            conn.commit()
            conn.close()

            self.load_history()

            messagebox.showinfo(
                "Success",
                "BMI record saved successfully!"
            )

        except sqlite3.Error as error:
            try:
                conn.close()
            except Exception:
                pass

            messagebox.showerror(
                "Database Error",
                f"Could not save record:\n{error}"
            )

    # ---------------- LOAD HISTORY ----------------

    def load_history(self):

        for item in self.history_table.get_children():
            self.history_table.delete(item)

        try:
            conn = sqlite3.connect(DB_NAME)

            cursor = conn.cursor()

            cursor.execute("""
                SELECT username, weight, height,
                       bmi, category, created_at
                FROM bmi_records
                ORDER BY id DESC
                LIMIT 100
            """)

            records = cursor.fetchall()
            conn.close()

            for record in records:

                name, weight, height, bmi, category, date = record

                self.history_table.insert(
                    "",
                    "end",
                    values=(
                        name,
                        f"{weight:.1f} kg",
                        f"{height:.2f} m",
                        f"{bmi:.2f}",
                        category,
                        date[:16]
                    )
                )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load history:\n{error}"
            )

    # ---------------- BMI TREND GRAPH ----------------

    def show_trend(self):

        name = self.name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "User Required",
                "Enter a user name to view their BMI trend."
            )
            return

        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT bmi, created_at
                FROM bmi_records
                WHERE username = ? COLLATE NOCASE
                ORDER BY created_at, id
            """, (name,))

            records = cursor.fetchall()
            conn.close()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not read graph data:\n{error}"
            )
            return

        if not records:
            messagebox.showinfo(
                "No History",
                f"No BMI records found for {name}."
            )
            return

        dates = [record[1] for record in records]
        values = [record[0] for record in records]

        graph_window = tk.Toplevel(self.root)
        graph_window.title(f"{name}'s BMI Trend")
        graph_window.geometry("850x550")
        graph_window.configure(bg=self.bg)

        tk.Label(
            graph_window,
            text=f"{name}'s BMI Trend",
            font=("Segoe UI", 20, "bold"),
            fg=self.white,
            bg=self.bg
        ).pack(pady=15)

        fig, ax = plt.subplots(figsize=(9, 4.5))

        fig.patch.set_facecolor("#1C293B")
        ax.set_facecolor("#1C293B")

        ax.plot(
            range(1, len(values) + 1),
            values,
            marker="o",
            linewidth=2,
            color="#A78BFA"
        )

        ax.axhline(
            18.5, linestyle="--", color="#38BDF8",
            label="Underweight boundary"
        )

        ax.axhline(
            25, linestyle="--", color="#22C55E",
            label="Normal upper boundary"
        )

        ax.axhline(
            30, linestyle="--", color="#EF4444",
            label="Obese boundary"
        )

        ax.set_xlabel("Record Number", color="white")
        ax.set_ylabel("BMI", color="white")
        ax.set_title("BMI History Over Time", color="white")

        ax.tick_params(colors="white")
        ax.grid(alpha=0.2)
        ax.legend(facecolor="#334155", labelcolor="white")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig, master=graph_window
        )

        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=15, pady=15
        )

    # ---------------- CLEAR FIELDS ----------------

    def clear_fields(self):

        self.name_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.height_entry.delete(0, tk.END)

        self.bmi_label.config(
            text="--",
            fg=self.white
        )

        self.category_label.config(
            text="Enter your details",
            fg=self.muted
        )


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    initialize_database()

    app = BMICalculator(root)

    root.mainloop()
