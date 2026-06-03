from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.app import App
from kivy.clock import Clock

class GameplayScreen(Screen):
    def __init__(self, **kwargs):
        super(GameplayScreen, self).__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical')

        # HUD
        self.hud = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), padding=10)
        self.hunger_label = Label(text="Hunger: 100")
        self.energy_label = Label(text="Energy: 100")
        self.sanity_label = Label(text="Sanity: 100")

        self.hud.add_widget(self.hunger_label)
        self.hud.add_widget(self.energy_label)
        self.hud.add_widget(self.sanity_label)

        self.layout.add_widget(self.hud)

        # Map / Main Area
        self.map_area = Label(text="[Map Area]\nExplore the Island!")
        self.layout.add_widget(self.map_area)

        self.add_widget(self.layout)

        # We need to bind to the event bus once the app is running
        Clock.schedule_once(self._bind_events)

    def _bind_events(self, dt):
        app = App.get_running_app()
        if app and hasattr(app, 'event_bus'):
            app.event_bus.subscribe("STATS_UPDATED", self.update_hud)

    def update_hud(self, stats):
        self.hunger_label.text = f"Hunger: {int(stats['hunger'])}"
        self.energy_label.text = f"Energy: {int(stats['energy'])}"
        self.sanity_label.text = f"Sanity: {int(stats['sanity'])}"
