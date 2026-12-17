import json
import threading
import urllib.request
import urllib.error

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView

from riya_voice import speak

Window.clearcolor = (0.035, 0.045, 0.09, 1)

MODEL = "gemini-2.5-flash"


class RiyaApp(App):

    def build(self):
        self.title = "PRADIP AI"
        self.history = []

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(9)
        )

        root.add_widget(Label(
            text="[b]PRADIP AI[/b]\n[color=ff99cc]RIYA - তোমার AI বন্ধু[/color]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=dp(85)
        ))

        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10),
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

        self.status = Label(
            text="RIYA প্রস্তুত",
            size_hint_y=None,
            height=dp(28)
        )
        root.add_widget(self.status)

        controls = BoxLayout(
            size_hint_y=None,
            height=dp(52),
            spacing=dp(8)
        )

        send_button = Button(text="SEND")
        send_button.bind(on_release=self.send_message)
        controls.add_widget(send_button)

        clear_button = Button(text="CLEAR")
        clear_button.bind(on_release=self.clear_chat)
        controls.add_widget(clear_button)

        root.add_widget(controls)
        return root

    def add_message(self, who, message):
        color = (
            (0.4, 0.9, 1, 1)
            if who == "RIYA"
            else (1, 0.8, 0.5, 1)
        )

        label = Label(
            text=f"{who}\n{message}",
            color=color,
            font_size="16sp",
            halign="left",
            valign="middle",
            size_hint_y=None,
            text_size=(Window.width - dp(55), None)
        )

        label.bind(
            texture_size=lambda obj, size:
            setattr(obj, "height", size[1] + dp(18))
        )

        self.chat.add_widget(label)

    def send_message(self, instance):
        message = self.message_input.text.strip()
        api_key = self.key_input.text.strip()

        if not api_key:
            self.status.text = "Gemini API Key দিতে হবে।"
            return

        if not message:
            self.status.text = "আগে একটি মেসেজ লেখো।"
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
            args=(api_key, list(self.history)),
            daemon=True
        ).start()

    def ask_ai(self, api_key, history):
        try:
            url = (
                "https://generativelanguage.googleapis.com/"
                f"v1beta/models/{MODEL}:generateContent"
            )

            payload = {
                "system_instruction": {
                    "parts": [{
                        "text": (
                            "তোমার নাম RIYA। তুমি PRADIP AI-এর "
                            "বন্ধুসুলভ বাংলা AI সহকারী। "
                            "সহজ ও পরিষ্কার বাংলায় উত্তর দেবে।"
                        )
                    }]
                },
                "contents": history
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

            answer = "".join(
                part.get("text", "")
                for part in result["candidates"][0]["content"]["parts"]
            ).strip()

            if not answer:
                raise ValueError("Gemini কোনো উত্তর দেয়নি।")

            self.history.append({
                "role": "model",
                "parts": [{"text": answer}]
            })

            Clock.schedule_once(
                lambda dt: self.show_answer(answer)
            )

        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8")
            except Exception:
                detail = str(e)

            Clock.schedule_once(
                lambda dt: self.show_error(detail)
            )

        except Exception as e:
            detail = str(e)
            Clock.schedule_once(
                lambda dt: self.show_error(detail)
            )

    def show_answer(self, answer):
        self.add_message("RIYA", answer)
        self.status.text = "RIYA উত্তর দিয়েছে।"

        try:
            speak(answer)
        except Exception:
            pass

    def show_error(self, error):
        self.status.text = "সংযোগ পরীক্ষা করো।"
        self.add_message(
            "RIYA",
            "দুঃখিত! সমস্যা হয়েছে:\n" + error
        )

    def clear_chat(self, instance):
        self.chat.clear_widgets()
        self.history = []

        self.add_message(
            "RIYA",
            "আবার কথা শুরু করি!"
        )

        self.status.text = "চ্যাট পরিষ্কার হয়েছে।"


if __name__ == "__main__":
    RiyaApp().run()
