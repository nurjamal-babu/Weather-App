
import customtkinter as ctk
from tkinter import *
from tkinter import messagebox
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
from datetime import datetime
import pytz
import requests
from PIL import Image, ImageTk
import sys
import os

#Login 
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

login_app = ctk.CTk()
login_app.title("Login")
login_app.geometry("400x500")
login_app.resizable(False, False)

def load_weather_app():
    login_app.destroy()

#main body
    root = ctk.CTk()
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root.geometry("950x740")
    root.title("Weather Forecast Application")
    root.resizable(False, False)

    def logout():
        root.destroy()
        os.execl(sys.executable, sys.executable, *sys.argv)

    progress = ctk.CTkProgressBar(master=root, width=400, height=2, mode="indeterminate")
    progress.place(x=180, y=75)

    def toggle_darkmode(choice):
        ctk.set_appearance_mode(choice.lower())

    def getWeather():
        city = entry.get().strip()
        if not city:
            return

        search_btn.configure(state="disabled")
        progress.start()
        root.update_idletasks()

        try:
            geolocator = Nominatim(user_agent="ModernWeatherApp")
            location = geolocator.geocode(city)
            if not location:
                raise ValueError("Location not found")

            lat = location.latitude
            lon = location.longitude

            tf = TimezoneFinder()
            tz_str = tf.timezone_at(lng=lon, lat=lat)

            timezone_label.configure(text=tz_str)
            lat_lon_label.configure(text=f"{lat:.2f}°N, {lon:.2f}°E")
            local_time = datetime.now(pytz.timezone(tz_str))
            clock_label.configure(text=local_time.strftime("%I:%M %p"))

            api_key = "5f6843f2f40e5dfb9a82ecca263eb663"
            cur_url = (
                f"https://api.openweathermap.org/data/2.5/weather?"
                f"lat={lat}&lon={lon}&units=metric&appid={api_key}"
            )
            cur = requests.get(cur_url).json()
            temperature_label.configure(text=f"{cur['main']['temp']:.1f}°C")
            description_label.configure(text=cur['weather'][0]['description'].title())
            humidity_label.configure(text=f"Humidity: {cur['main']['humidity']}%")
            pressure_label.configure(text=f"Pressure: {cur['main']['pressure']} hPa")
            wind_label.configure(text=f"Wind: {cur['wind']['speed']} m/s")

            fc_url = f"https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&units=metric&appid={api_key}"
            fc = requests.get(fc_url).json()

            if 'daily' not in fc:
                raise ValueError("No daily forecast data found.")

            days = [datetime.utcfromtimestamp(d['dt']).strftime('%a') for d in fc['daily'][:7]]
            temps = [d['temp']['day'] for d in fc['daily'][:7]]
            icons = [d['weather'][0]['icon'] for d in fc['daily'][:7]]
            summaries = [d.get('summary', d['weather'][0]['description']) for d in fc['daily'][:7]]
            min_temps = [d['temp']['min'] for d in fc['daily'][:7]]
            max_temps = [d['temp']['max'] for d in fc['daily'][:7]]

            for i in range(7):
                day_labels[i].configure(text=days[i])
                temp_labels[i].configure(text=f"{temps[i]:.1f}°C")

                code = icons[i]
                if code not in icon_cache:
                    url = f"http://openweathermap.org/img/wn/{code}@2x.png"
                    resp = requests.get(url, stream=True)
                    img = Image.open(resp.raw).resize((50, 50))
                    icon_cache[code] = ImageTk.PhotoImage(img)

                icon_labels[i].configure(image=icon_cache[code])
                icon_labels[i].image = icon_cache[code]

                min_max_text = f"Min: {min_temps[i]:.1f}°C\nMax: {max_temps[i]:.1f}°C"
                summary_text = summaries[i]

                if hasattr(card_frames[i], 'min_max_label'):
                    card_frames[i].min_max_label.configure(text=min_max_text)
                    card_frames[i].summary_label.configure(text=summary_text)
                else:
                    min_max_label = ctk.CTkLabel(card_frames[i], text=min_max_text, font=("Helvetica", 12), fg_color=colors[i])
                    min_max_label.pack()
                    card_frames[i].min_max_label = min_max_label

                    summary_label = ctk.CTkLabel(card_frames[i], text=summary_text, font=("Helvetica", 10), fg_color=colors[i], wraplength=110)
                    summary_label.pack()
                    card_frames[i].summary_label = summary_label

        except Exception as e:
            print("Error fetching weather:", e)

        progress.stop()
        search_btn.configure(state="normal")

    mode_menu = ctk.CTkOptionMenu(master=root, values=["Light", "Dark", "System"], command=toggle_darkmode, width=100)
    mode_menu.set("Light")
    mode_menu.place(x=820, y=30)

    entry = ctk.CTkEntry(master=root, placeholder_text="Enter City", width=400, height=40)
    entry.place(x=180, y=30)
    search_btn = ctk.CTkButton(master=root, text="Search", command=getWeather, width=120, height=40)
    search_btn.place(x=600, y=30)

    info_frame = ctk.CTkFrame(master=root, width=880, height=200, corner_radius=15)
    info_frame.place(x=35, y=90)

    clock_label = ctk.CTkLabel(info_frame, text="--:--", font=("Helvetica", 30, "bold"))
    clock_label.place(x=30, y=20)

    timezone_label = ctk.CTkLabel(info_frame, text="Timezone", font=("Helvetica", 20))
    timezone_label.place(x=30, y=80)

    lat_lon_label = ctk.CTkLabel(info_frame, text="Lat/Lon", font=("Helvetica", 16))
    lat_lon_label.place(x=30, y=120)

    temperature_label = ctk.CTkLabel(info_frame, text="0.0°C", font=("Helvetica", 50, "bold"))
    temperature_label.place(x=600, y=30)

    description_label = ctk.CTkLabel(info_frame, text="Description", font=("Helvetica", 20))
    description_label.place(x=600, y=110)

    detail_frame = ctk.CTkFrame(master=root, width=880, height=100, corner_radius=15)
    detail_frame.place(x=35, y=310)

    humidity_label = ctk.CTkLabel(detail_frame, text="Humidity: --%", font=("Helvetica", 18))
    humidity_label.place(x=50, y=30)

    pressure_label = ctk.CTkLabel(detail_frame, text="Pressure: -- hPa", font=("Helvetica", 18))
    pressure_label.place(x=350, y=30)

    wind_label = ctk.CTkLabel(detail_frame, text="Wind: -- m/s", font=("Helvetica", 18))
    wind_label.place(x=650, y=30)

    forecast_frame = ctk.CTkFrame(master=root, width=880, height=250, corner_radius=15)
    forecast_frame.place(x=35, y=430)

    colors = ["#4DA8F0", "#4388E6", "#4FC7E6", "#4FD6A0", "#F6C04E", "#F5A981", "#F66B6B"]
    day = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    card_frames, day_labels, icon_labels, temp_labels = [], [], [], []

    card_width = 120
    card_spacing = 10

    for i in range(7):
        card = ctk.CTkFrame(forecast_frame, width=card_width, height=210, corner_radius=15, fg_color=colors[i])
        card.place(x=10 + i * (card_width + card_spacing), y=20)
        card.bind("<Enter>", lambda e, f=card: f.configure(border_width=2, border_color="#ffffff"))
        card.bind("<Leave>", lambda e, f=card: f.configure(border_width=0))
        card_frames.append(card)

        dl = ctk.CTkLabel(card, text=day[i], font=("Helvetica", 16, "bold"), fg_color=colors[i])
        dl.pack(pady=(15, 5))
        day_labels.append(dl)

        il = ctk.CTkLabel(card, text="", width=50, height=50, fg_color=None)
        il.pack(pady=5)
        icon_labels.append(il)

        tl = ctk.CTkLabel(card, text="-°C", font=("Helvetica", 16, "bold"), fg_color=colors[i])
        tl.pack(pady=(5, 15))
        temp_labels.append(tl)

    footer = ctk.CTkLabel(root, text="Developed by saima | babu || fahim | wasif | shihab, © 2025", font=("Helvetica", 12))
    footer.place(x=360, y=700)

    root.mainloop()

# ---------------- Login UI ---------------- #

ctk.CTkLabel(login_app, text="Login", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=30)

email_entry = ctk.CTkEntry(login_app, placeholder_text="Username", width=280, height=40)
email_entry.pack(pady=10)

password_entry = ctk.CTkEntry(login_app, placeholder_text="Password", width=280, height=40, show="*")
password_entry.pack(pady=10)

def toggle_password():
    if password_entry.cget("show") == "":
        password_entry.configure(show="*")
        show_pass_btn.configure(text="👁 Show")
    else:
        password_entry.configure(show="")
        show_pass_btn.configure(text="🙈 Hide")

show_pass_btn = ctk.CTkButton(login_app, text="👁 Show", command=toggle_password, width=80, height=25,
                               fg_color="transparent", text_color="#1e90ff", hover=False)
show_pass_btn.pack(pady=2)

def login():
    email = email_entry.get()
    password = password_entry.get()
    if email == "admin" and password == "admin":
        messagebox.showinfo("Login", "✅ Login Successful!")
        load_weather_app()
    else:
        messagebox.showerror("Login Failed", "❌ Invalid credentials.")

login_btn = ctk.CTkButton(login_app, text="Login", command=login, width=280, height=40)
login_btn.pack(pady=20)

ctk.CTkLabel(login_app, text="Don't have an account? Register", text_color="gray").pack(pady=10)

login_app.mainloop()
