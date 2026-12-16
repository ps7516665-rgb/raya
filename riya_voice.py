from plyer import tts

CHARACTER_NAME = "RIYA"

def speak(text):
    try:
        tts.speak(str(text))
    except Exception as error:
        print("RIYA VOICE ERROR:", error)
