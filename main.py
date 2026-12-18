import json
import threading
import urllib.request
import urllib.error
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView

from riya_voice import speak

MODEL = "gemini-3.5-flash-lite"
FONT = str(Path(__file__).parent / "assets" / "bengali.ttf")

LabelBase.register(name="Bangla", fn_regular=FONT)

Window.clearcolor = (0.035, 0.045, 0.09, 1)


class BLabel(Label):
    def __init__(self, **kwargs):
        kwargs.setdefault("font_name", "Bangla")
        super().__init__(**kwargs)


class BButton(Button):
    def __init__(self, **kwargs):
        kwargs.setdefault("font_name", "Bangla")
        super().__init__(**kwargs)


class RiyaApp(App):

    def build(self):
        self.title = "PRADIP AI"
        self.history = []
        self.api_file = Path(self.user_data_dir) / "gemini_key.txt"

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        root.add_widget(BLabel(
            text="[b]PRADIP AI[/b]\n[color=ff80c0]RIYA - YOUR AI FRIEND[/color]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=dp(85)
        ))

        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(12),
            padding=dp(6)
        )
        self.chat.bind(minimum_height=self.chat.setter("height"))

        self.scroll = ScrollView()
        self.scroll.add_widget(self.chat)
        root.add_widget(self.scroll)

        self.add_message(
            "RIYA",
            "Hello! I am RIYA. YOUR AI FRIEND. Ask me anything."
        )

        self.message_input = TextInput(
            hint_text="Type your message here...",
            font_name="Bangla",
            font_size="17sp",
            multiline=True,
            size_hint_y=None,
            height=dp(85),
            padding=dp(12)
        )
        root.add_widget(self.message_input)

        self.status = BLabel(
            text="RIYA IS READY",
            size_hint_y=None,
            height=dp(28)
        )
        root.add_widget(self.status)

        key_row = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(6)
        )

        self.key_input = TextInput(
            hint_text="ENTER GEMINI API KEY",
            font_name="Bangla",
            multiline=False,
            password=True
        )
        key_row.add_widget(self.key_input)

        save_key = BButton(text="KEY SAVE")
        save_key.bind(on_release=self.save_key)
        key_row.add_widget(save_key)
        root.add_widget(key_row)

        controls = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        send = BButton(text="SEND")
        send.bind(on_release=self.send_message)
        controls.add_widget(send)

        clear = BButton(text="CLEAR")
        clear.bind(on_release=self.clear_chat)
        controls.add_widget(clear)

        root.add_widget(controls)

        if self.api_file.exists():
            self.key_input.text = self.api_file.read_text().strip()

        return root

    def add_message(self, who, message):
        color = (
            (0.4, 0.9, 1, 1)
            if who == "RIYA"
            else (1, 0.8, 0.5, 1)
        )

        label = BLabel(
            text=f"[b]{who}[/b]\n{message}",
            markup=True,
            color=color,
            font_size="16sp",
            halign="left",
            valign="middle",
            size_hint_y=None,
            text_size=(Window.width - dp(45), None)
        )

        label.bind(
            texture_size=lambda obj, size:
            setattr(obj, "height", size[1] + dp(18))
        )

        self.chat.add_widget(label)
        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0), 0.2
        )

    def save_key(self, instance):
        key = self.key_input.text.strip()

        if not key:
            self.status.text = "Please enter your API Key first."
            return

        self.api_file.write_text(key)
        self.status.text = "Gemini API Key saved successfully."

    def send_message(self, instance):
        message = self.message_input.text.strip()
        key = self.key_input.text.strip()

        if not message:
            self.status.text = "Please type a message first."
            return

        if not key:
            self.status.text = "Please enter your Gemini API Key first."
            return

        self.api_file.write_text(key)
        self.message_input.text = ""
        self.add_message("YOU", message)

        self.history.append({
            "role": "user",
            "parts": [{"text": message}]
        })

        self.status.text = "RIYA IS THINKING..."

        threading.Thread(
            target=self.ask_ai,
            args=(key, list(self.history)),
            daemon=True
        ).start()

    def ask_ai(self, key, history):
        try:
            url = (
                "https://generativelanguage.googleapis.com/"
                f"v1beta/models/{MODEL}:generateContent"
            )

            payload = {
                "system_instruction": {
                    "parts": [{
                        "text": (
                            "Your name is RIYA. You are PRADIP AI's "
                            "friendly AI assistant. "
                            "Reply in simple, clear English."
                        )
                    }]
                },
                "contents": history
            }

            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": key
                },
                method="POST"
            )

            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = "".join(
                p.get("text", "")
                for p in result["candidates"][0]["content"]["parts"]
            ).strip()

            if not answer:
                raise ValueError("RIYA returned no answer.")

            self.history.append({
                "role": "model",
                "parts": [{"text": answer}]
            })

            Clock.schedule_once(lambda dt: self.show_answer(answer))

        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            Clock.schedule_once(lambda dt: self.show_error(detail))

        except Exception as e:
            detail = str(e)
            Clock.schedule_once(lambda dt: self.show_error(detail))

    def show_answer(self, answer):
        self.add_message("RIYA", answer)
        self.status.text = "RIYA HAS REPLIED."

        try:
            speak(answer)
        except Exception:
            pass

    def show_error(self, error):
        self.status.text = "CONNECTION ERROR."
        self.add_message("RIYA", "ERROR: " + error)

    def clear_chat(self, instance):
        self.chat.clear_widgets()
        self.history = []
        self.add_message("RIYA", "LET'S START AGAIN!")
        self.status.text = "CHAT CLEARED."


if __name__ == "__main__":
    RiyaApp().run()
