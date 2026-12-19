import math
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget


WORLD_SIZE = 900
CITY_SIZE = 720
MAX_WANTED = 5
MISSION_REWARD = 750


class CityWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.player = [0.0, 0.0]
        self.camera = [0.0, 0.0]
        self.cash = 500
        self.wanted = 0
        self.wanted_cooldown = 0
        self.mission_complete = False
        self.direction = [0.0, 0.0]
        self.police = []
        self.buildings = []
        self.vehicles = []
        self.mission = [-260.0, -260.0]

        random.seed(48)
        for block_x in range(-300, 301, 150):
            for block_z in range(-300, 301, 150):
                if abs(block_x) % 300 == 0 and abs(block_z) % 300 == 0:
                    continue
                self.buildings.append([
                    block_x,
                    block_z,
                    random.randint(58, 96),
                    random.randint(58, 96),
                ])

        for index, position in enumerate(
            ((-300, -80), (0, 80), (300, -230), (-150, 150), (150, 300))
        ):
            self.vehicles.append([position[0], position[1], index])

        self.bind(size=self.on_draw, pos=self.on_draw)
        Clock.schedule_interval(self.update, 1 / 60)

    def world_to_screen(self, x, y):
        scale = min(self.width, self.height) / 900
        return (
            self.center_x + (x - self.camera[0]) * scale,
            self.center_y + (y - self.camera[1]) * scale,
        )

    def on_draw(self, *_args):
        self.canvas.clear()
        with self.canvas:
            Color(0.14, 0.20, 0.16)
            Rectangle(pos=self.pos, size=self.size)

            scale = min(self.width, self.height) / 900
            left = self.center_x - (CITY_SIZE / 2 - self.camera[0]) * scale
            bottom = self.center_y - (CITY_SIZE / 2 - self.camera[1]) * scale
            Color(0.16, 0.22, 0.18)
            Rectangle(
                pos=(left, bottom),
                size=(CITY_SIZE * scale, CITY_SIZE * scale),
            )

            for offset in (-300, -150, 0, 150, 300):
                x, y = self.world_to_screen(offset, 0)
                Color(0.18, 0.19, 0.21)
                Rectangle(pos=(x - 17 * scale, self.pos[1]), size=(34 * scale, self.height))
                Rectangle(pos=(self.pos[0], y - 17 * scale), size=(self.width, 34 * scale))

            for x, y, width, height in self.buildings:
                screen_x, screen_y = self.world_to_screen(x, y)
                Color(width / 255, height / 255, 0.28)
                building_size = 78 * scale
                Rectangle(
                    pos=(screen_x - building_size / 2, screen_y - building_size / 2),
                    size=(building_size, building_size),
                )

            if not self.mission_complete:
                mission_x, mission_y = self.world_to_screen(*self.mission)
                Color(1, 0.70, 0.18)
                Rectangle(
                    pos=(mission_x - 8 * scale, mission_y - 8 * scale),
                    size=(16 * scale, 16 * scale),
                )

            for car_x, car_y, index in self.vehicles:
                screen_x, screen_y = self.world_to_screen(car_x, car_y)
                Color(0.25, 0.55, 0.9) if index % 2 == 0 else Color(0.75, 0.15, 0.15)
                Rectangle(
                    pos=(screen_x - 5 * scale, screen_y - 9 * scale),
                    size=(10 * scale, 18 * scale),
                )

            for police_x, police_y in self.police:
                screen_x, screen_y = self.world_to_screen(police_x, police_y)
                Color(0.12, 0.28, 0.75)
                Rectangle(
                    pos=(screen_x - 4 * scale, screen_y - 4 * scale),
                    size=(8 * scale, 8 * scale),
                )

            player_x, player_y = self.world_to_screen(*self.player)
            Color(0.95, 0.95, 0.95)
            Rectangle(pos=(player_x - 5 * scale, player_y - 5 * scale), size=(10 * scale, 10 * scale))

    def update(self, dt):
        speed = 130 * dt
        self.player[0] += self.direction[0] * speed
        self.player[1] += self.direction[1] * speed
        self.player[0] = max(-340, min(340, self.player[0]))
        self.player[1] = max(-340, min(340, self.player[1]))
        self.camera = self.player.copy()

        if self.wanted > 0:
            self.wanted_cooldown -= dt
            if self.wanted_cooldown <= 0:
                self.wanted = max(0, self.wanted - 1)
                self.wanted_cooldown = 12

            while len(self.police) < self.wanted:
                angle = random.uniform(0, math.tau)
                distance = random.randint(35, 55)
                self.police.append([
                    self.player[0] + math.cos(angle) * distance,
                    self.player[1] + math.sin(angle) * distance,
                ])
            while len(self.police) > self.wanted:
                self.police.pop()

            for index, police in enumerate(self.police):
                dx = self.player[0] - police[0]
                dy = self.player[1] - police[1]
                distance = math.hypot(dx, dy)
                if distance > 5:
                    police[0] += dx / distance * 55 * dt
                    police[1] += dy / distance * 55 * dt
                elif random.random() < dt:
                    self.cash = max(0, self.cash - 1)

        self.on_draw()

    def add_heat(self):
        self.wanted = min(MAX_WANTED, self.wanted + 1)
        self.wanted_cooldown = 25

    def interact(self):
        if not self.mission_complete:
            distance = math.hypot(
                self.player[0] - self.mission[0],
                self.player[1] - self.mission[1],
            )
            if distance < 28:
                self.mission_complete = True
                self.cash += MISSION_REWARD


class MidnightApp(App):
    def build(self):
        self.title = "Midnight Hussle"
        root = BoxLayout(orientation="vertical")

        self.city = CityWidget()
        root.add_widget(self.city)

        hud = BoxLayout(size_hint=(1, None), height=dp(64))
        self.cash_label = Label(
            text="$ 500",
            color=(0.37, 1, 0.57, 1),
            font_size=dp(20),
        )
        self.wanted_label = Label(
            text="WANTED: ------",
            color=(1, 0.39, 0.39, 1),
            font_size=dp(18),
        )
        self.status_label = Label(
            text="Reach the golden marker",
            color=(1, 0.82, 0.39, 1),
            font_size=dp(17),
        )
        hud.add_widget(self.cash_label)
        hud.add_widget(self.status_label)
        hud.add_widget(self.wanted_label)
        root.add_widget(hud)

        controls = BoxLayout(size_hint=(1, None), height=dp(170))

        movement = BoxLayout(orientation="vertical", size_hint=(0.55, 1))
        up_row = BoxLayout()
        up_row.add_widget(Label())
        up_row.add_widget(self.make_direction_button("UP", 0, 1))
        up_row.add_widget(Label())
        movement.add_widget(up_row)

        middle_row = BoxLayout()
        middle_row.add_widget(self.make_direction_button("LEFT", -1, 0))
        middle_row.add_widget(Label())
        middle_row.add_widget(self.make_direction_button("RIGHT", 1, 0))
        movement.add_widget(middle_row)

        down_row = BoxLayout()
        down_row.add_widget(Label())
        down_row.add_widget(self.make_direction_button("DOWN", 0, -1))
        down_row.add_widget(Label())
        movement.add_widget(down_row)
        controls.add_widget(movement)

        actions = BoxLayout(size_hint=(0.45, 1))
        interact = Button(text="E\nINTERACT", font_size=dp(17))
        interact.bind(on_release=lambda *_args: self.interact())
        crime = Button(text="X\nCRIME", font_size=dp(17))
        crime.bind(on_release=lambda *_args: self.report_crime())
        actions.add_widget(interact)
        actions.add_widget(crime)
        controls.add_widget(actions)
        root.add_widget(controls)

        Clock.schedule_interval(self.refresh_hud, 1 / 10)
        return root

    def make_direction_button(self, text, dx, dy):
        button = Button(text=text, font_size=dp(14))

        def press(*_args):
            self.city.direction[0] += dx
            self.city.direction[1] += dy

        def release(*_args):
            self.city.direction[0] -= dx
            self.city.direction[1] -= dy

        button.bind(on_press=press)
        button.bind(on_release=release)
        return button

    def interact(self):
        self.city.interact()
        self.refresh_hud()

    def report_crime(self):
        self.city.add_heat()
        self.refresh_hud()

    def refresh_hud(self, *_args):
        self.cash_label.text = f"$ {self.city.cash}"
        stars = "*" * self.city.wanted + "-" * (MAX_WANTED - self.city.wanted)
        self.wanted_label.text = f"WANTED: {stars}"
        if self.city.mission_complete:
            self.status_label.text = f"Mission complete - $ {MISSION_REWARD}"
        else:
            self.status_label.text = "Reach the golden marker"


if __name__ == "__main__":
    MidnightApp().run()
