from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from ui.screens.main_menu import MainMenu
from ui.screens.gameplay import GameplayScreen
from core.event_bus import EventBus
from core.game_manager import GameManager

class IQIslandApp(App):
    def build(self):
        self.event_bus = EventBus()
        self.game_manager = GameManager(self.event_bus)

        sm = ScreenManager()
        sm.add_widget(MainMenu(name='main_menu'))
        sm.add_widget(GameplayScreen(name='gameplay'))
        return sm

if __name__ == '__main__':
    IQIslandApp().run()
