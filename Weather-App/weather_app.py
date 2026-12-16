
import tkinter as tk
from tkinter import ttk, messagebox
import requests
import threading
from datetime import datetime


# ================= CONFIGURATION =================

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: ("Clear Sky", "☀"),
    1: ("Mainly Clear", "🌤"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁"),
    45: ("Foggy", "🌫"),
    48: ("Foggy", "🌫"),
    51: ("Light Drizzle", "🌦"),
    53: ("Drizzle", "🌦"),
    55: ("Heavy Drizzle", "🌧"),
    61: ("Light Rain", "🌧"),
    63: ("Moderate Rain", "🌧"),
    65: ("Heavy Rain", "🌧"),
    71: ("Light Snow", "❄"),
    73: ("Snow", "❄"),
    75: ("Heavy Snow", "❄"),
    80: ("Rain Showers", "🌦"),
    81: ("Rain Showers", "🌧"),
    82: ("Heavy Showers", "⛈"),
    95: ("Thunderstorm", "⛈"),
    96: ("Thunderstorm with Hail", "⛈"),
    99: ("Heavy Thunderstorm", "⛈")
}

THEMES = {
    "sunny": {
        "bg": "#FFF7ED",
        "card": "#FFFFFF",
        "hero": "#FFEDD5",
        "text": "#431407",
        "muted": "#9A3412",
        "accent": "#EA580C",
        "border": "#FED7AA"
    },
    "cloudy": {
        "bg": "#E2E8F0",
        "card": "#F8FAFC",
        "hero": "#CBD5E1",
        "text": "#1E293B",
        "muted": "#475569",
        "accent": "#475569",
        "border": "#CBD5E1"
    },
    "rainy": {
        "bg": "#0F2742",
        "card": "#1E3A5F",
        "hero": "#294B70",
        "text": "#F8FAFC",
        "muted": "#BFDBFE",
        "accent": "#38BDF8",
        "border": "#365A7D"
    },
    "snowy": {
        "bg": "#E0F2FE",
        "card": "#F0F9FF",
        "hero": "#BAE6FD",
        "text": "#082F49",
        "muted": "#0369A1",
        "accent": "#0284C7",
        "border": "#BAE6FD"
    },
    "stormy": {
        "bg": "#211C35",
        "card": "#342D50",
        "hero": "#40365E",
        "text": "#FFFFFF",
        "muted": "#DDD6FE",
        "accent": "#A78BFA",
        "border": "#51466F"
    },
    "night": {
        "bg": "#0B1220",
        "card": "#172338",
        "hero": "#1E304B",
        "text": "#F8FAFC",
        "muted": "#A5B4CC",
        "accent": "#38BDF8",
        "border": "#293D58"
    }
}


# ================= WEATHER APPLICATION =================

class WeatherApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Atmos | Advanced Weather Dashboard")
        self.root.geometry("1150x900")
        self.root.minsize(850, 650)

        self.theme = THEMES["night"]
        self.weather_data = None
        self.last_city = ""
        self.loading = False

        self.setup_ui()

    # ================= UI HELPERS =================

    def label(self, parent, text, size=11, bold=False,
              color=None, bg=None, **kwargs):

        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            fg=color or self.theme["text"],
            bg=bg or self.theme["bg"],
            **kwargs
        )

    def make_card(self, parent, bg=None, padx=16, pady=14):

        return tk.Frame(
            parent,
            bg=bg or self.theme["card"],
            padx=padx,
            pady=pady,
            highlightthickness=1,
            highlightbackground=self.theme["border"]
        )

    def section_title(self, parent, title, subtitle=None):

        frame = tk.Frame(parent, bg=self.theme["bg"])
        frame.pack(fill="x", pady=(22, 10))

        self.label(
            frame,
            title,
            14,
            True
        ).pack(anchor="w")

        if subtitle:
            self.label(
                frame,
                subtitle,
                9,
                color=self.theme["muted"]
            ).pack(anchor="w", pady=(3, 0))

        return frame

    # ================= MAIN UI =================

    def setup_ui(self):

        self.root.configure(bg=self.theme["bg"])

        # Scrollable container
        container = tk.Frame(
            self.root,
            bg=self.theme["bg"]
        )
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            container,
            bg=self.theme["bg"],
            highlightthickness=0
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.main = tk.Frame(
            self.canvas,
            bg=self.theme["bg"],
            padx=30,
            pady=24
        )

        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.main,
            anchor="nw"
        )

        self.main.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.window_id,
                width=event.width
            )
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            lambda event: self.canvas.yview_scroll(
                int(-event.delta / 120), "units"
            )
        )

        self.build_header()
        self.build_search()
        self.build_current_weather()
        self.build_details()
        self.build_hourly()
        self.build_daily()

        self.footer = self.label(
            self.main,
            "ATMOS WEATHER • POWERED BY OPEN-METEO",
            9,
            color=self.theme["muted"]
        )
        self.footer.pack(pady=25)

    # ================= HEADER =================

    def build_header(self):

        header = tk.Frame(
            self.main,
            bg=self.theme["bg"]
        )
        header.pack(fill="x")

        self.brand = self.label(
            header,
            "ATMOS ☁",
            27,
            True
        )
        self.brand.pack(side="left")

        self.status = self.label(
            header,
            "● READY TO EXPLORE",
            9,
            True,
            self.theme["accent"]
        )
        self.status.pack(side="right", pady=12)

        self.subtitle = self.label(
            self.main,
            "Your personal weather companion",
            10,
            color=self.theme["muted"]
        )
        self.subtitle.pack(anchor="w", pady=(3, 12))

    # ================= SEARCH =================

    def build_search(self):

        frame = self.make_card(
            self.main,
            padx=12,
            pady=12
        )
        frame.pack(fill="x", pady=10)

        self.city_entry = tk.Entry(
            frame,
            font=("Segoe UI", 12),
            bg="#FFFFFF",
            fg="#111827",
            relief="flat",
            insertbackground="#111827"
        )
        self.city_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=11,
            padx=(0, 12)
        )

        self.city_entry.insert(0, "Enter city name")
        self.city_entry.bind(
            "<FocusIn>",
            self.clear_placeholder
        )
        self.city_entry.bind(
            "<Return>",
            lambda event: self.search_weather()
        )

        self.search_btn = tk.Button(
            frame,
            text="SEARCH",
            command=self.search_weather,
            bg="#0284C7",
            fg="white",
            activebackground="#0369A1",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            padx=20,
            pady=9
        )
        self.search_btn.pack(side="left")

        self.refresh_btn = tk.Button(
            frame,
            text="↻",
            command=self.refresh_weather,
            bg="#059669",
            fg="white",
            activebackground="#047857",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 16, "bold"),
            cursor="hand2",
            padx=13
        )
        self.refresh_btn.pack(side="left", padx=(8, 0))

    def clear_placeholder(self, event):

        if self.city_entry.get() == "Enter city name":
            self.city_entry.delete(0, tk.END)

    # ================= CURRENT WEATHER =================

    def build_current_weather(self):

        self.location = self.label(
            self.main,
            "📍 Search a city to see weather",
            19,
            True
        )
        self.location.pack(anchor="w", pady=(20, 3))

        self.local_time = self.label(
            self.main,
            "Live local weather information",
            10,
            color=self.theme["muted"]
        )
        self.local_time.pack(anchor="w", pady=(0, 12))

        self.hero = self.make_card(
            self.main,
            bg=self.theme["hero"],
            padx=25,
            pady=25
        )
        self.hero.pack(fill="x")

        self.weather_icon = self.label(
            self.hero,
            "☁",
            52,
            True,
            bg=self.theme["hero"]
        )
        self.weather_icon.pack()

        self.temperature = self.label(
            self.hero,
            "--°C",
            48,
            True,
            bg=self.theme["hero"]
        )
        self.temperature.pack(pady=2)

        self.condition = self.label(
            self.hero,
            "Waiting for weather data",
            15,
            bg=self.theme["hero"]
        )
        self.condition.pack()

        self.feels = self.label(
            self.hero,
            "Feels like --°C",
            10,
            color=self.theme["muted"],
            bg=self.theme["hero"]
        )
        self.feels.pack(pady=(8, 0))

    # ================= WEATHER DETAILS =================

    def build_details(self):

        self.section_title(
            self.main,
            "WEATHER DETAILS",
            "Everything you need to know about today's weather"
        )

        self.details_frame = tk.Frame(
            self.main,
            bg=self.theme["bg"]
        )
        self.details_frame.pack(fill="x")

        self.detail_values = {}

        details = [
            ("Humidity", "💧", "--"),
            ("Wind Speed", "🌬", "--"),
            ("Wind Direction", "🧭", "--"),
            ("Rain Probability", "🌧", "--"),
            ("Sunrise", "🌅", "--"),
            ("Sunset", "🌇", "--")
        ]

        for i, (name, icon, default) in enumerate(details):

            card = self.make_card(
                self.details_frame,
                padx=12,
                pady=16
            )
            card.grid(
                row=i // 3,
                column=i % 3,
                padx=6,
                pady=6,
                sticky="nsew"
            )

            self.label(
                card,
                f"{icon}  {name}",
                10,
                True,
                color=self.theme["muted"],
                bg=self.theme["card"]
            ).pack()

            value = self.label(
                card,
                default,
                17,
                True,
                bg=self.theme["card"]
            )
            value.pack(pady=(9, 0))

            self.detail_values[name] = value

        for i in range(3):
            self.details_frame.columnconfigure(i, weight=1)

    # ================= HOURLY FORECAST =================

    def build_hourly(self):

        self.section_title(
            self.main,
            "HOURLY FORECAST",
            "Weather conditions for the next 6 hours"
        )

        self.hourly_frame = tk.Frame(
            self.main,
            bg=self.theme["bg"]
        )
        self.hourly_frame.pack(fill="x")

    def display_hourly(self, hourly, current_time):

        for widget in self.hourly_frame.winfo_children():
            widget.destroy()

        current_hour = current_time[:13]

        start = 0
        for index, time in enumerate(hourly["time"]):
            if time[:13] == current_hour:
                start = index
                break

        for i in range(start, min(start + 6, len(hourly["time"]))):

            code = hourly["weather_code"][i]
            condition, icon = WEATHER_CODES.get(
                code, ("Unknown", "🌡")
            )

            hour = hourly["time"][i].split("T")[1]

            card = self.make_card(
                self.hourly_frame,
                padx=10,
                pady=12
            )
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=4
            )

            self.label(
                card,
                hour,
                9,
                color=self.theme["muted"],
                bg=self.theme["card"]
            ).pack()

            self.label(
                card,
                icon,
                24,
                bg=self.theme["card"]
            ).pack(pady=5)

            self.label(
                card,
                f"{hourly['temperature_2m'][i]}°",
                13,
                True,
                bg=self.theme["card"]
            ).pack()

            self.label(
                card,
                f"Rain {hourly['precipitation_probability'][i]}%",
                8,
                color=self.theme["muted"],
                bg=self.theme["card"]
            ).pack(pady=(5, 0))

    # ================= 7 DAY FORECAST =================

    def build_daily(self):

        self.section_title(
            self.main,
            "7-DAY FORECAST",
            "Plan your week with upcoming weather conditions"
        )

        self.daily_frame = tk.Frame(
            self.main,
            bg=self.theme["bg"]
        )
        self.daily_frame.pack(fill="x")

    def display_daily(self, daily):

        for widget in self.daily_frame.winfo_children():
            widget.destroy()

        for i in range(len(daily["time"])):

            code = daily["weather_code"][i]
            condition, icon = WEATHER_CODES.get(
                code, ("Unknown", "🌡")
            )

            date = datetime.strptime(
                daily["time"][i], "%Y-%m-%d"
            )

            day = "Today" if i == 0 else date.strftime("%a")

            card = self.make_card(
                self.daily_frame,
                padx=8,
                pady=12
            )
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=3
            )

            self.label(
                card,
                day,
                10,
                True,
                bg=self.theme["card"]
            ).pack()

            self.label(
                card,
                date.strftime("%d %b"),
                8,
                color=self.theme["muted"],
                bg=self.theme["card"]
            ).pack()

            self.label(
                card,
                icon,
                21,
                bg=self.theme["card"]
            ).pack(pady=5)

            self.label(
                card,
                f"{daily['temperature_2m_max'][i]}°",
                11,
                True,
                bg=self.theme["card"]
            ).pack()

            self.label(
                card,
                f"{daily['temperature_2m_min'][i]}°",
                10,
                color=self.theme["muted"],
                bg=self.theme["card"]
            ).pack()

    # ================= SEARCH WEATHER =================

    def search_weather(self):

        if self.loading:
            return

        city = self.city_entry.get().strip()

        if not city or city == "Enter city name":
            messagebox.showwarning(
                "City Required",
                "Please enter a city name."
            )
            return

        self.last_city = city
        self.loading = True

        self.search_btn.config(
            state="disabled",
            text="LOADING..."
        )

        self.status.config(text="● FETCHING WEATHER...")

        threading.Thread(
            target=self.fetch_weather,
            args=(city,),
            daemon=True
        ).start()

    def refresh_weather(self):

        if self.last_city:
            self.city_entry.delete(0, tk.END)
            self.city_entry.insert(0, self.last_city)
            self.search_weather()
        else:
            self.search_weather()

    # ================= API REQUESTS =================

    def fetch_weather(self, city):

        try:

            geo = requests.get(
                GEO_URL,
                params={
                    "name": city,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                },
                timeout=15
            )

            geo.raise_for_status()

            results = geo.json().get("results", [])

            if not results:
                raise ValueError("City not found. Please check spelling.")

            place = results[0]

            response = requests.get(
                WEATHER_URL,
                params={
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "apparent_temperature,"
                        "is_day,"
                        "precipitation,"
                        "weather_code,"
                        "wind_speed_10m,"
                        "wind_direction_10m"
                    ),
                    "hourly": (
                        "temperature_2m,"
                        "precipitation_probability,"
                        "weather_code"
                    ),
                    "daily": (
                        "weather_code,"
                        "temperature_2m_max,"
                        "temperature_2m_min,"
                        "sunrise,"
                        "sunset"
                    ),
                    "timezone": "auto",
                    "forecast_days": 7
                },
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            self.root.after(
                0,
                lambda: self.display_weather(place, data)
            )

        except Exception as error:

            self.root.after(
                0,
                lambda msg=str(error): self.show_error(msg)
            )

    # ================= DISPLAY WEATHER =================

    def display_weather(self, place, data):

        try:
            current = data["current"]
            hourly = data["hourly"]
            daily = data["daily"]

            code = current["weather_code"]

            condition, icon = WEATHER_CODES.get(
                code, ("Unknown Weather", "🌡")
            )

            temperature = current["temperature_2m"]
            feels = current["apparent_temperature"]

            is_day = current["is_day"]

            # Dynamic theme
            if not is_day:
                theme_name = "night"
            elif code >= 95:
                theme_name = "stormy"
            elif code in [71, 73, 75]:
                theme_name = "snowy"
            elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
                theme_name = "rainy"
            elif code in [2, 3, 45, 48]:
                theme_name = "cloudy"
            else:
                theme_name = "sunny"

            self.apply_theme(theme_name)

            # Location
            location = place["name"]

            if place.get("admin1"):
                location += ", " + place["admin1"]

            if place.get("country"):
                location += ", " + place["country"]

            self.location.config(text=f"📍 {location}")

            self.local_time.config(
                text="Local time: " +
                current["time"].replace("T", " ")
            )

            # Main weather
            self.weather_icon.config(text=icon)
            self.temperature.config(text=f"{temperature}°C")
            self.condition.config(text=condition)
            self.feels.config(text=f"Feels like {feels}°C")

            # Weather details
            values = {
                "Humidity": f"{current['relative_humidity_2m']}%",
                "Wind Speed": f"{current['wind_speed_10m']} km/h",
                "Wind Direction": f"{current['wind_direction_10m']}°",
                "Rain Probability": (
                    f"{hourly['precipitation_probability'][0]}%"
                ),
                "Sunrise": daily["sunrise"][0].split("T")[1],
                "Sunset": daily["sunset"][0].split("T")[1]
            }

            for name, value in values.items():
                self.detail_values[name].config(text=value)

            self.display_hourly(hourly, current["time"])
            self.display_daily(daily)

            self.status.config(text="● WEATHER UPDATED")

        except Exception as error:
            messagebox.showerror(
                "Display Error",
                str(error)
            )

        finally:
            self.loading = False
            self.search_btn.config(
                state="normal",
                text="SEARCH"
            )

    # ================= DYNAMIC THEME =================

    def apply_theme(self, theme_name):

        self.theme = THEMES[theme_name]

        bg = self.theme["bg"]
        card = self.theme["card"]
        hero = self.theme["hero"]
        text = self.theme["text"]
        muted = self.theme["muted"]

        self.root.configure(bg=bg)
        self.canvas.configure(bg=bg)
        self.main.configure(bg=bg)

        # Recolor dashboard widgets
        def recolor(widget, inherited_bg):

            if isinstance(widget, tk.Frame):

                current_bg = inherited_bg

                if widget == self.hero:
                    current_bg = hero
                elif widget in self.details_frame.winfo_children():
                    current_bg = card
                elif widget in self.hourly_frame.winfo_children():
                    current_bg = card
                elif widget in self.daily_frame.winfo_children():
                    current_bg = card
                elif widget in self.main.winfo_children():
                    current_bg = bg
                elif widget == self.details_frame:
                    current_bg = bg
                elif widget == self.hourly_frame:
                    current_bg = bg
                elif widget == self.daily_frame:
                    current_bg = bg

                widget.configure(bg=current_bg)

                for child in widget.winfo_children():
                    recolor(child, current_bg)

            elif isinstance(widget, tk.Label):

                parent = widget.master

                if parent == self.hero:
                    widget.configure(bg=hero, fg=text)
                elif parent in self.details_frame.winfo_children():
                    widget.configure(bg=card, fg=text)
                elif parent in self.hourly_frame.winfo_children():
                    widget.configure(bg=card, fg=text)
                elif parent in self.daily_frame.winfo_children():
                    widget.configure(bg=card, fg=text)
                else:
                    widget.configure(bg=inherited_bg, fg=text)

        recolor(self.main, bg)

        # Keep muted subtitle colors
        self.subtitle.configure(fg=muted)
        self.local_time.configure(fg=muted)
        self.feels.configure(fg=muted)
        self.footer.configure(fg=muted)
        self.status.configure(fg=self.theme["accent"])

        # Update card backgrounds and borders
        for frame in (
            self.details_frame,
            self.hourly_frame,
            self.daily_frame
        ):
            for child in frame.winfo_children():
                child.configure(
                    bg=card,
                    highlightbackground=self.theme["border"]
                )

        self.hero.configure(
            bg=hero,
            highlightbackground=self.theme["border"]
        )

        self.canvas.configure(bg=bg)

    # ================= ERROR HANDLING =================

    def show_error(self, error):

        self.loading = False

        self.search_btn.config(
            state="normal",
            text="SEARCH"
        )

        self.status.config(text="● WEATHER UPDATE FAILED")

        messagebox.showerror(
            "Weather Error",
            str(error)
        )


# ================= RUN APPLICATION =================

if __name__ == "__main__":

    root = tk.Tk()

    app = WeatherApp(root)

    root.mainloop()
