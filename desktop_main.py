import math
import random

from ursina import (
    Button,
    Entity,
    Text,
    Ursina,
    Vec3,
    camera,
    color,
    held_keys,
    mouse,
    scene,
    window,
)
from ursina.lights import DirectionalLight
from ursina.prefabs.first_person_controller import FirstPersonController


WORLD_SIZE = 900
MAX_WANTED = 5
MISSION_REWARD = 750

app = Ursina(borderless=False)
window.title = "Midnight Hussle"
window.color = color.rgb(18, 22, 34)
window.size = (1280, 720)

scene.fog_density = (0, 0.002)

sun = DirectionalLight()
sun.look_at(Vec3(1, -1, -1))

world = Entity()

ground = Entity(
    parent=world,
    model="plane",
    scale=WORLD_SIZE,
    texture="white_cube",
    texture_scale=(WORLD_SIZE / 10, WORLD_SIZE / 10),
    color=color.rgb(35, 55, 38),
    collider="box",
)

road_positions = (-300, -150, 0, 150, 300)
for offset in road_positions:
    Entity(
        parent=world,
        model="cube",
        position=(offset, 0.03, 0),
        scale=(34, 0.08, WORLD_SIZE),
        color=color.rgb(48, 50, 54),
        collider="box",
    )
    Entity(
        parent=world,
        model="cube",
        position=(0, 0.04, offset),
        scale=(WORLD_SIZE, 0.08, 34),
        color=color.rgb(48, 50, 54),
        collider="box",
    )

random.seed(48)
for block_x in range(-375, 376, 150):
    for block_z in range(-375, 376, 150):
        if abs(block_x) % 300 == 0 and abs(block_z) % 300 == 0:
            continue
        height = random.randint(30, 110)
        building = Entity(
            parent=world,
            model="cube",
            position=(block_x, height / 2, block_z),
            scale=(78, height, 78),
            color=color.rgb(
                random.randint(55, 95),
                random.randint(55, 95),
                random.randint(65, 105),
            ),
            collider="box",
        )
        building.rotation_y = random.choice((0, 90))

player = FirstPersonController(
    position=(0, 2, 0),
    speed=12,
    jump_height=1.5,
)
player.cursor.visible = True
player.mouse_sensitivity = (0, 0)

camera.position = (0, 12, -16)
camera.rotation_x = 25

vehicles = []


def make_vehicle(name, position, vehicle_color):
    car = Entity(
        parent=world,
        name=name,
        model="cube",
        position=position,
        scale=(5, 1.4, 9),
        color=vehicle_color,
        collider="box",
    )
    Entity(
        parent=car,
        model="cube",
        position=(0, 1.25, -0.8),
        scale=(4, 1.4, 4.5),
        color=vehicle_color.tint(-0.15),
        collider="box",
    )
    Entity(
        parent=car,
        model="cube",
        position=(-2.55, -0.2, 2.5),
        scale=(0.35, 1, 2),
        color=color.black,
    )
    Entity(
        parent=car,
        model="cube",
        position=(2.55, -0.2, 2.5),
        scale=(0.35, 1, 2),
        color=color.black,
    )
    car.speed = 0
    car.heading = 0
    return car


vehicle_spawns = (
    (-300, 2, -80),
    (0, 2, 80),
    (300, 2, -230),
    (-150, 2, 150),
    (150, 2, 300),
)
for index, position in enumerate(vehicle_spawns):
    vehicles.append(
        make_vehicle(
            f"Vehicle-{index}",
            position,
            color.azure if index % 2 == 0 else color.red,
        )
    )

mission_marker = Entity(
    parent=world,
    model="cube",
    position=(-300, 1.2, -300),
    scale=(8, 0.5, 8),
    color=color.rgb(255, 180, 45),
)
mission_marker.unlit = True
mission_active = True

cash = 500
wanted = 0
wanted_cooldown = 0
active_vehicle = None
police = []
mission_complete = False

cash_text = Text(
    text=f"$ {cash}",
    position=(-0.85, 0.45),
    scale=1.4,
    origin=(-0.5, 0),
    color=color.rgb(95, 255, 145),
)
wanted_text = Text(
    text="WANTED: *" + "*" * wanted,
    position=(-0.85, 0.39),
    scale=1.2,
    origin=(-0.5, 0),
    color=color.rgb(255, 100, 100),
)
mission_text = Text(
    text="Reach the golden marker",
    y=-0.44,
    scale=1.15,
    origin=(0, 0),
    color=color.rgb(255, 210, 100),
)
help_text = Text(
    text="WASD / touch buttons: Move   E: Interact   X: Crime",
    position=(0.85, -0.45),
    origin=(0.5, 0),
    scale=0.9,
    color=color.white,
)

touch_buttons = {}


def make_touch_button(label, position, action):
    button = Button(
        text=label,
        position=position,
        scale=(0.10, 0.10),
        color=color.rgba(20, 24, 34, 200),
        origin=(0, 0),
    )
    button.action = action
    return button


touch_buttons["w"] = make_touch_button("UP", (-0.78, -0.20), "w")
touch_buttons["s"] = make_touch_button("DOWN", (-0.78, -0.38), "s")
touch_buttons["a"] = make_touch_button("LEFT", (-0.88, -0.29), "a")
touch_buttons["d"] = make_touch_button("RIGHT", (-0.68, -0.29), "d")

interact_button = make_touch_button("E", (0.68, -0.24), "e")
crime_button = make_touch_button("X", (0.82, -0.24), "x")

interact_button.on_click = lambda: input("e")
crime_button.on_click = lambda: input("x")


def touch_direction(direction):
    return mouse.left and touch_buttons[direction].hovered


def update_hud():
    cash_text.text = f"$ {cash}"
    wanted_text.text = "WANTED: " + "*" * wanted + "-" * (MAX_WANTED - wanted)
    if mission_complete:
        mission_text.text = f"Mission complete - $ {MISSION_REWARD} earned"
    elif active_vehicle:
        mission_text.text = "Vehicle mode - E: Exit"
    else:
        mission_text.text = "Reach the golden marker"


def add_heat(amount=1):
    global wanted, wanted_cooldown
    wanted = min(MAX_WANTED, wanted + amount)
    wanted_cooldown = 25
    update_hud()


def spawn_police():
    for index in range(wanted):
        if len(police) > index:
            continue
        angle = random.uniform(0, math.tau)
        distance = random.randint(28, 45)
        target = active_vehicle.position if active_vehicle else player.position
        officer = Entity(
            parent=world,
            model="cube",
            position=target + Vec3(
                math.cos(angle) * distance,
                1,
                math.sin(angle) * distance,
            ),
            scale=(2, 2.5, 2),
            color=color.rgb(30, 55, 100),
            collider="box",
        )
        police.append(officer)


def remove_excess_police():
    while len(police) > wanted:
        police.pop().disable()


def complete_mission():
    global mission_active, mission_complete, cash
    if not mission_active:
        return
    mission_active = False
    mission_complete = True
    cash += MISSION_REWARD
    mission_marker.disable()
    update_hud()


def input(key):
    global active_vehicle, wanted

    if key == "x":
        add_heat()

    if key == "e":
        if mission_active:
            source_position = active_vehicle.position if active_vehicle else player.position
            distance = (source_position - mission_marker.position).length()
            if distance < 12:
                complete_mission()
                return

        if active_vehicle:
            exit_position = active_vehicle.position + Vec3(6, 2, 0)
            active_vehicle = None
            player.enabled = True
            player.position = exit_position
            update_hud()
            return

        nearest = None
        nearest_distance = 7
        for car in vehicles:
            distance = (player.position - car.position).length()
            if distance < nearest_distance:
                nearest = car
                nearest_distance = distance

        if nearest:
            active_vehicle = nearest
            player.enabled = False
            update_hud()


def update():
    global wanted, wanted_cooldown, cash

    wanted_cooldown -= 1 * app.time.dt
    if wanted > 0 and wanted_cooldown <= 0:
        wanted -= 1
        wanted_cooldown = 12
        remove_excess_police()
        update_hud()

    if wanted > 0:
        spawn_police()
        target = active_vehicle.position if active_vehicle else player.position
        for officer in police:
            direction = target - officer.position
            if direction.length() > 3:
                officer.look_at_2d(target)
                officer.position += direction.normalized() * 7 * app.time.dt
            elif (active_vehicle or player).enabled:
                cash = max(0, cash - 1)
                update_hud()

    if active_vehicle:
        car = active_vehicle
        accelerating = held_keys["w"] or touch_direction("w")
        reversing = held_keys["s"] or touch_direction("s")
        turning_left = held_keys["a"] or touch_direction("a")
        turning_right = held_keys["d"] or touch_direction("d")

        if accelerating:
            car.speed = min(car.speed + 28 * app.time.dt, 32)
        elif reversing:
            car.speed = max(car.speed - 20 * app.time.dt, -16)
        else:
            car.speed *= max(0, 1 - 2 * app.time.dt)

        if turning_left:
            car.rotation_y -= 75 * app.time.dt * (1 if car.speed >= 0 else -1)
        if turning_right:
            car.rotation_y += 75 * app.time.dt * (1 if car.speed >= 0 else -1)

        heading = car.rotation_y * math.pi / 180
        car.position += Vec3(
            math.sin(heading) * car.speed * app.time.dt,
            0,
            math.cos(heading) * car.speed * app.time.dt,
        )
        player.position = car.position + Vec3(0, 1, 0)
    else:
        movement_speed = 12 * app.time.dt
        if held_keys["w"] or touch_direction("w"):
            player.position += Vec3(0, 0, movement_speed)
        if held_keys["s"] or touch_direction("s"):
            player.position -= Vec3(0, 0, movement_speed)
        if held_keys["a"] or touch_direction("a"):
            player.position -= Vec3(movement_speed, 0, 0)
        if held_keys["d"] or touch_direction("d"):
            player.position += Vec3(movement_speed, 0, 0)

    target_position = (
        active_vehicle.position if active_vehicle else player.position
    )
    camera.position = camera.position.lerp(
        target_position + Vec3(0, 10, -16),
        min(1, app.time.dt * 5),
    )
    camera.look_at(target_position)


update_hud()
app.run()
