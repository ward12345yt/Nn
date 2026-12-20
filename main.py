from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.clock import Clock
import threading
import requests
import socket
import time

Window.clearcolor = (0, 0, 0, 1)

class WardApp(App):
    def build(self):
        self.title = "ورد الاستقلالي"
        root = BoxLayout(orientation="vertical", padding=10, spacing=8)

        title = Label(text="ورد الاستقلالي", color=(1,0,0,1), font_size=24, size_hint_y=0.1)
        root.add_widget(title)

        self.input = TextInput(hint_text="أدخل الهدف هنا", multiline=False, size_hint_y=0.1,
                               background_color=(0.1,0.1,0.1,1), foreground_color=(1,0,0,1))
        root.add_widget(self.input)

        btn_box = BoxLayout(size_hint_y=0.15, spacing=5)
        buttons = [
            ("فحص IP", self.do_ip),
            ("فحص موقع", self.do_site),
            ("فحص ثغرات", self.do_vuln),
            ("بحث يوزر", self.do_user),
        ]
        for text, func in buttons:
            b = Button(text=text, background_color=(0.5,0,0,1), color=(1,1,1,1))
            b.bind(on_press=func)
            btn_box.add_widget(b)
        root.add_widget(btn_box)

        self.console = Label(text="الكونسول جاهز...\n", color=(1,0,0,1), size_hint_y=None, halign="right", valign="top")
        self.console.bind(texture_size=self.console.setter("size"))
        scroll = ScrollView()
        scroll.add_widget(self.console)
        root.add_widget(scroll)

        return root

    def log(self, msg):
        def update(dt):
            self.console.text += f"[{time.strftime('%H:%M:%S')}] {msg}\n"
        Clock.schedule_once(update, 0)

    def do_ip(self, instance):
        target = self.input.text.strip()
        if not target:
            self.log("أدخل IP أو دومين")
            return
        self.log(f"فحص: {target}")
        def work():
            try:
                ip = socket.gethostbyname(target)
                self.log(f"IP: {ip}")
                r = requests.get(f"http://ip-api.com/json/{ip}", timeout=6).json()
                if r.get("status") == "success":
                    self.log(f"الدولة: {r.get('country')}")
                    self.log(f"المدينة: {r.get('city')}")
                    self.log(f"ISP: {r.get('isp')}")
            except Exception as e:
                self.log(str(e))
        threading.Thread(target=work, daemon=True).start()

    def do_site(self, instance):
        url = self.input.text.strip()
        if not url:
            self.log("أدخل رابط")
            return
        if not url.startswith("http"):
            url = "https://" + url
        self.log(f"فحص موقع: {url}")
        def work():
            try:
                r = requests.get(url, timeout=8)
                self.log(f"كود: {r.status_code}")
                self.log(f"سيرفر: {r.headers.get('Server', '?')}")
            except Exception as e:
                self.log(str(e))
        threading.Thread(target=work, daemon=True).start()

    def do_vuln(self, instance):
        url = self.input.text.strip()
        if not url:
            self.log("أدخل رابط")
            return
        if not url.startswith("http"):
            url = "https://" + url
        self.log(f"فحص ثغرات: {url}")
        def work():
            try:
                r = requests.get(url, timeout=8)
                if "X-Frame-Options" not in r.headers:
                    self.log("[ثغرة] Missing X-Frame-Options")
                if "Content-Security-Policy" not in r.headers:
                    self.log("[ثغرة] Missing CSP")
                self.log("فحص أولي مكتمل")
            except Exception as e:
                self.log(str(e))
        threading.Thread(target=work, daemon=True).start()

    def do_user(self, instance):
        user = self.input.text.strip()
        if not user:
            self.log("أدخل يوزر")
            return
        self.log(f"بحث عن: {user}")
        def work():
            sites = [f"https://github.com/{user}", f"https://twitter.com/{user}", f"https://instagram.com/{user}"]
            for s in sites:
                try:
                    r = requests.get(s, timeout=5)
                    status = "موجود" if r.status_code == 200 else "غير موجود"
                    self.log(f"{status}: {s}")
                except:
                    self.log(f"فشل: {s}")
        threading.Thread(target=work, daemon=True).start()

if __name__ == "__main__":
    WardApp().run()
