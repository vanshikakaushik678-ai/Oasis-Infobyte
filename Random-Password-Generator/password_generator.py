
import tkinter as tk
from tkinter import ttk, messagebox
import secrets
import string


class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure Password Generator")
        self.root.geometry("650x720")
        self.root.resizable(False, False)
        self.root.configure(bg="#111827")

        self.history = []
        self.current_password = ""

        self.setup_ui()

    def setup_ui(self):
        # Main heading
        tk.Label(
            self.root,
            text="SECURE PASSWORD GENERATOR",
            font=("Arial", 21, "bold"),
            bg="#111827",
            fg="#38BDF8"
        ).pack(pady=(25, 5))

        tk.Label(
            self.root,
            text="Create strong and random passwords",
            font=("Arial", 11),
            bg="#111827",
            fg="#9CA3AF"
        ).pack(pady=(0, 20))

        # Main container
        main = tk.Frame(self.root, bg="#1F2937", padx=25, pady=20)
        main.pack(fill="both", padx=30, pady=5)

        # Password length
        tk.Label(
            main,
            text="Password Length",
            font=("Arial", 12, "bold"),
            bg="#1F2937",
            fg="white"
        ).pack(anchor="w")

        self.length_var = tk.IntVar(value=16)

        self.length_scale = tk.Scale(
            main,
            from_=8,
            to=64,
            orient="horizontal",
            variable=self.length_var,
            bg="#1F2937",
            fg="white",
            highlightthickness=0,
            troughcolor="#374151",
            activebackground="#38BDF8",
            length=540
        )
        self.length_scale.pack(fill="x", pady=5)

        # Character options
        tk.Label(
            main,
            text="Include Characters",
            font=("Arial", 12, "bold"),
            bg="#1F2937",
            fg="white"
        ).pack(anchor="w", pady=(15, 8))

        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.digit_var = tk.BooleanVar(value=True)
        self.symbol_var = tk.BooleanVar(value=True)

        options = [
            ("Uppercase (A-Z)", self.upper_var),
            ("Lowercase (a-z)", self.lower_var),
            ("Numbers (0-9)", self.digit_var),
            ("Symbols (!@#$)", self.symbol_var)
        ]

        for text, variable in options:
            tk.Checkbutton(
                main,
                text=text,
                variable=variable,
                bg="#1F2937",
                fg="white",
                selectcolor="#374151",
                activebackground="#1F2937",
                activeforeground="white",
                font=("Arial", 10)
            ).pack(anchor="w", pady=2)

        # Generate button
        tk.Button(
            main,
            text="GENERATE PASSWORD",
            command=self.generate_password,
            font=("Arial", 12, "bold"),
            bg="#0284C7",
            fg="white",
            activebackground="#0369A1",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=10
        ).pack(fill="x", pady=(20, 15))

        # Password output
        tk.Label(
            main,
            text="Your Password",
            font=("Arial", 11, "bold"),
            bg="#1F2937",
            fg="white"
        ).pack(anchor="w")

        output_frame = tk.Frame(main, bg="#374151")
        output_frame.pack(fill="x", pady=8)

        self.password_var = tk.StringVar()

        self.password_entry = tk.Entry(
            output_frame,
            textvariable=self.password_var,
            font=("Consolas", 13),
            bg="#374151",
            fg="#38BDF8",
            insertbackground="white",
            relief="flat",
            justify="center",
            state="readonly"
        )
        self.password_entry.pack(fill="x", padx=10, pady=12)

        # Copy button
        tk.Button(
            main,
            text="COPY PASSWORD",
            command=self.copy_password,
            bg="#059669",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            pady=8
        ).pack(fill="x", pady=5)

        # Strength indicator
        self.strength_label = tk.Label(
            main,
            text="Password Strength: Not Generated",
            font=("Arial", 11, "bold"),
            bg="#1F2937",
            fg="#9CA3AF"
        )
        self.strength_label.pack(pady=10)

        # History section
        history_frame = tk.Frame(self.root, bg="#111827")
        history_frame.pack(fill="both", padx=30, pady=15)

        tk.Label(
            history_frame,
            text="Recent Passwords (Masked)",
            font=("Arial", 12, "bold"),
            bg="#111827",
            fg="white"
        ).pack(anchor="w", pady=5)

        self.history_list = tk.Listbox(
            history_frame,
            height=5,
            bg="#1F2937",
            fg="#D1D5DB",
            font=("Consolas", 10),
            selectbackground="#0284C7",
            relief="flat"
        )
        self.history_list.pack(fill="x")

        tk.Button(
            history_frame,
            text="Copy Selected Password",
            command=self.copy_selected,
            bg="#4B5563",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(pady=8)

        tk.Label(
            self.root,
            text="Passwords are kept only in memory during this session.",
            font=("Arial", 9),
            bg="#111827",
            fg="#6B7280"
        ).pack(pady=5)

    def generate_password(self):
        length = self.length_var.get()

        characters = ""
        required = []

        if self.upper_var.get():
            characters += string.ascii_uppercase
            required.append(secrets.choice(string.ascii_uppercase))

        if self.lower_var.get():
            characters += string.ascii_lowercase
            required.append(secrets.choice(string.ascii_lowercase))

        if self.digit_var.get():
            characters += string.digits
            required.append(secrets.choice(string.digits))

        if self.symbol_var.get():
            symbols = "!@#$%^&*()-_=+[]{}?"
            characters += symbols
            required.append(secrets.choice(symbols))

        if not characters:
            messagebox.showwarning(
                "Selection Required",
                "Please select at least one character type."
            )
            return

        if length < len(required):
            messagebox.showwarning(
                "Invalid Length",
                "Password length is too small for selected options."
            )
            return

        # Add one character from each selected category
        password_chars = required.copy()

        # Fill remaining positions securely
        for _ in range(length - len(password_chars)):
            password_chars.append(secrets.choice(characters))

        # Securely shuffle characters
        secrets.SystemRandom().shuffle(password_chars)

        password = "".join(password_chars)

        self.current_password = password
        self.password_var.set(password)

        self.update_strength(password)
        self.add_to_history(password)

    def update_strength(self, password):
        score = 0

        if len(password) >= 12:
            score += 1

        if len(password) >= 16:
            score += 1

        if any(c.isupper() for c in password):
            score += 1

        if any(c.islower() for c in password):
            score += 1

        if any(c.isdigit() for c in password):
            score += 1

        if any(c in "!@#$%^&*()-_=+[]{}?" for c in password):
            score += 1

        if score <= 2:
            text = "Password Strength: Weak"
            color = "#F87171"
        elif score <= 4:
            text = "Password Strength: Medium"
            color = "#FBBF24"
        else:
            text = "Password Strength: Strong"
            color = "#34D399"

        self.strength_label.config(text=text, fg=color)

    def copy_password(self):
        if not self.current_password:
            messagebox.showwarning(
                "No Password",
                "Generate a password first."
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(self.current_password)
        self.root.update()

        messagebox.showinfo(
            "Copied",
            "Password copied to clipboard!"
        )

    def add_to_history(self, password):
        self.history.insert(0, password)

        # Keep only the latest 5 passwords
        self.history = self.history[:5]

        self.history_list.delete(0, tk.END)

        for item in self.history:
            masked = "*" * len(item)
            self.history_list.insert(tk.END, masked)

    def copy_selected(self):
        selection = self.history_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No Selection",
                "Please select a password from history."
            )
            return

        password = self.history[selection[0]]

        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        self.root.update()

        messagebox.showinfo(
            "Copied",
            "Selected password copied to clipboard!"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGenerator(root)
    root.mainloop()
