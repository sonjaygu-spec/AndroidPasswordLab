
import hashlib
import itertools
import string
import threading
import time

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.uix.spinner import Spinner


class PasswordLab(App):

    def build(self):
        self.stop_event = threading.Event()
        self.running = False

        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=12
        )

        layout.add_widget(Label(
            text="ANDROID PASSWORD LAB",
            font_size=24
        ))

        layout.add_widget(Label(
            text="OFFLINE SECURITY TESTING"
        ))

        self.password = TextInput(
            hint_text="Enter test password",
            multiline=False
        )
        layout.add_widget(self.password)

        self.charset = Spinner(
            text="Lowercase",
            values=["Lowercase", "Letters + Numbers"]
        )
        layout.add_widget(self.charset)

        self.length = TextInput(
            text="3",
            hint_text="Maximum length (1-4)",
            multiline=False,
            input_filter="int"
        )
        layout.add_widget(self.length)

        self.progress = ProgressBar(
            max=100,
            value=0
        )
        layout.add_widget(self.progress)

        self.status = Label(text="Ready")
        layout.add_widget(self.status)

        start = Button(text="START TEST")
        start.bind(on_press=self.start_test)
        layout.add_widget(start)

        stop = Button(text="STOP")
        stop.bind(on_press=self.stop_test)
        layout.add_widget(stop)

        return layout

    def start_test(self, instance):
        if self.running:
            return

        password = self.password.text

        if not password:
            self.status.text = "Enter a test password"
            return

        try:
            maximum = int(self.length.text)
            if not 1 <= maximum <= 4:
                raise ValueError
        except ValueError:
            self.status.text = "Length must be 1-4"
            return

        self.stop_event.clear()
        self.running = True

        threading.Thread(
            target=self.run_test,
            args=(password, maximum),
            daemon=True
        ).start()

    def run_test(self, password, maximum):
        chars = string.ascii_lowercase

        if self.charset.text == "Letters + Numbers":
            chars += string.digits

        target = hashlib.sha256(
            password.encode()
        ).hexdigest()

        total = sum(
            len(chars) ** n
            for n in range(1, maximum + 1)
        )

        attempts = 0
        started = time.time()

        for length in range(1, maximum + 1):
            for item in itertools.product(chars, repeat=length):

                if self.stop_event.is_set():
                    self.finish("Stopped")
                    return

                guess = "".join(item)
                attempts += 1

                result = hashlib.sha256(
                    guess.encode()
                ).hexdigest()

                if result == target:
                    self.finish(
                        f"FOUND: {guess} | {attempts} attempts"
                    )
                    return

                if attempts % 1000 == 0:
                    elapsed = max(time.time() - started, 0.001)
                    percent = attempts / total * 100
                    speed = attempts / elapsed

                    Clock.schedule_once(
                        lambda dt, p=percent, a=attempts, s=speed:
                        self.update(p, a, s)
                    )

        self.finish("Not found in selected range")

    def update(self, percent, attempts, speed):
        self.progress.value = percent
        self.status.text = (
            f"{percent:.1f}% | "
            f"{attempts:,} attempts | "
            f"{speed:.0f}/sec"
        )

    def finish(self, message):
        Clock.schedule_once(
            lambda dt: self.show_result(message)
        )

    def show_result(self, message):
        self.status.text = message
        self.running = False

    def stop_test(self, instance):
        self.stop_event.set()


if __name__ == "__main__":
    PasswordLab().run()
