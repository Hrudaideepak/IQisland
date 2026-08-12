"""Grid display of the player's inventory contents."""

from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label

from core.inventory import Inventory

_EMPTY_TEXT = "Inventory is empty"


class InventoryGrid(GridLayout):
    """Renders ``<item> x<count>`` rows for an :class:`Inventory`."""

    def __init__(self, inventory: Inventory | None = None, **kwargs):
        kwargs.setdefault("cols", 1)
        kwargs.setdefault("spacing", 4)
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("row_default_height", 32)
        super().__init__(**kwargs)
        self._inventory = inventory or Inventory()
        self.refresh()

    def set_inventory(self, inventory: Inventory) -> None:
        self._inventory = inventory
        self.refresh()

    def refresh(self) -> None:
        """Rebuild rows from the current inventory contents."""
        self.clear_widgets()
        if not any(True for _ in self._inventory):
            self.add_widget(Label(text=_EMPTY_TEXT, size_hint_y=None, height=32))
        else:
            for item_id in sorted(self._inventory):
                self.add_widget(
                    Label(
                        text=f"{item_id} x{self._inventory.count(item_id)}",
                        size_hint_y=None,
                        height=32,
                    )
                )
        self.height = 32 * max(1, len(self.children))
