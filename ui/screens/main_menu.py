from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.app import App

class MainMenu(Screen):
    def __init__(self, **kwargs):
        super(MainMenu, self).__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=50, spacing=20)

        title = Label(text="IQIsland", font_size=50, size_hint=(1, 0.4))
        layout.add_widget(title)

        btn_start = Button(text="Start Game", size_hint=(1, 0.2))
        btn_start.bind(on_press=self.start_game)
        layout.add_widget(btn_start)

        btn_settings = Button(text="Settings", size_hint=(1, 0.2))
        layout.add_widget(btn_settings)

        self.add_widget(layout)

    def start_game(self, instance):
        self.manager.current = 'gameplay'
