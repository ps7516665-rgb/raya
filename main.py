import json
import threading
import urllib.request
import urllib.error

from kivy.app import App
from riya_voice import speak
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle


Window.clearcolor = (0.035, 0.045, 0.09, 1)


class RiyaApp(App):

    def build(self):
        self.title = "PRADIP AI - RIYA"
        self.history = []

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        with root.canvas.before:
            Color(0.035, 0.045, 0.09, 1)
            self.bg = RoundedRectangle(
                pos=root.pos, size=root.size
            )
        root.bind(
            pos=lambda *_: setattr(self.bg, "pos", root.pos),
            size=lambda *_: setattr(self.bg, "size", root.size)
        )

        header = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(125),
            spacing=dp(4)
        )

        header.add_widget(Label(
            text="[b]PRADIP AI[/b]",
            markup=True,
            font_size="27sp",
            color=(0.35, 0.8, 1, 1)
        ))

        header.add_widget(Label(
            text="[b]RIYA[/b]  •  তোমার AI বন্ধু",
            markup=True,
            font_size="21sp",
            color=(1, 0.65, 0.85, 1)
        ))

        header.add_widget(Label(
            text="🤖  3D Cartoon Character Coming Soon",
            font_size="14sp",
            color=(0.7, 0.8, 1, 1)
        ))

        root.add_widget(header)

        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(9),
            padding=dp(5)
        )
        self.chat.bind(
            minimum_height=self.chat.setter("height")
        )

        scroll = ScrollView()
        scroll.add_widget(self.chat)
        root.add_widget(scroll)

        self.add_message(
            "RIYA",
            "নমস্কার! আমি রিয়া। তোমার AI বন্ধু। আমাকে কিছু জিজ্ঞাসা করো।"
        )

        self.key_input = TextInput(
            hint_text="Gemini API Key এখানে দাও",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(48),
            padding=dp(12)
        )
        root.add_widget(self.key_input)

        self.message_input = TextInput(
            hint_text="রিয়াকে বাংলায় কিছু লেখো...",
            multiline=True,
            size_hint_y=None,
            height=dp(75),
            padding=dp(12)
        )
        root.add_widget(self.message_input)

        controls = BoxLayout(
            size_hint_y=None,
            height=dp(52),
            spacing=dp(8)
        )

        send_button = Button(
            text="SEND",
            background_normal="",
            background_color=(0.1, 0.48, 0.85, 1)
        )
        send_button.bind(on_press=self.send_message)
        controls.add_widget(send_button)

        clear_button = Button(
            text="CLEAR",
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.35, 0.25, 0.4, 1)
        )
        clear_button.bind(on_press=self.clear_chat)
        controls.add_widget(clear_button)

        root.add_widget(controls)

        self.status = Label(
            text="RIYA প্রস্তুত",
            size_hint_y=None,
            height=dp(25),
            color=(0.5, 0.9, 0.7, 1)
        )
        root.add_widget(self.status)

        return root

    def add_message(self, who, message):
        color = (
            (0.45, 0.85, 1, 1)
            if who == "RIYA"
            else (1, 0.8, 0.5, 1)
        )

        label = Label(
            text=f"[b]{who}[/b]\n{message}",
            markup=True,
            color=color,
            font_size="16sp",
            halign="left",
            valign="middle",
            size_hint_y=None,
            text_size=(Window.width - dp(55), None)
        )

        label.bind(
            texture_size=lambda instance, size:
            setattr(instance, "height", size[1] + dp(18))
        )

        self.chat.add_widget(label)

    def send_message(self, instance):
        message = self.message_input.text.strip()
        api_key = self.key_input.text.strip()

        if not message:
            self.status.text = "আগে একটি মেসেজ লেখো।"
            return

        if not api_key:
            self.status.text = "Gemini API Key দিতে হবে।"
            return

        self.message_input.text = ""
        self.add_message("তুমি", message)
        self.history.append({
            "role": "user",
            "parts": [{"text": message}]
        })

        self.status.text = "RIYA উত্তর তৈরি করছে..."
        threading.Thread(
            target=self.ask_ai,
            args=(api_key,),
            daemon=True
        ).start()

    def ask_ai(self, api_key):
        try:
            url = (
                "https://generativelanguage.googleapis.com/"
                "v1beta/models/gemini-3.8-flash:generateContent"
            )

            payload = {
                "system_instruction": {
                    "parts": [{
                        "text": (
                            "তোমার নাম RIYA। তুমি PRADIP AI-এর "
                            "বন্ধুসুলভ বাংলা AI সহকারী। "
                            "ব্যবহারকারীর সঙ্গে সহজ ও পরিষ্কার বাংলায় কথা বলবে।"
                        )
                    }]
                },
                "contents": self.history
            }

            data = json.dumps(payload).encode("utf-8")

            request = urllib.request.Request(
                url,
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key
                },
                method="POST"
            )

            with urllib.request.urlopen(
                request, timeout=60
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            answer = result["candidates"][0]["content"]["parts"][0]["text"]

            self.history.append({
                "role": "model",
                "parts": [{"text": answer}]
            })

            Clock.schedule_once(
                lambda dt: self.show_answer(answer)
            )

        except urllib.error.HTTPError as error:
            detail = error.read().decode(
                "utf-8", errors="replace"
            )
            Clock.schedule_once(
                lambda dt: self.show_error(
                    f"API Error {error.code}: {detail[:500]}"
                )
            )

        except Exception as error:
            Clock.schedule_once(
                lambda dt: self.show_error(str(error))
            )

    def show_answer(self, answer):
        self.add_message("RIYA", answer)
        self.status.text = "RIYA উত্তর দিয়েছে।"
        speak(answer)

    def show_error(self, error):
        self.add_message("RIYA", "দুঃখিত, সমস্যা হয়েছে: " + error)
        self.status.text = "সংযোগ পরীক্ষা করো।"

    def clear_chat(self, instance):
        self.chat.clear_widgets()
        self.history = []
        self.add_message("RIYA", "আবার কথা শুরু করি!")
        self.status.text = "চ্যাট পরিষ্কার হয়েছে।"


if __name__ == "__main__":
    RiyaApp().run()
