# Midnight-Hussle

This repository contains two implementations:

- A Python 3D original open-world prototype using Ursina/Panda3D
- An earlier Roblox/Rojo prototype

## Python 3D game

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

### Python controls

- `W`, `A`, `S`, `D`: move or drive
- Mouse: look
- `E`: enter or exit a vehicle, or complete a nearby mission
- `X`: report a crime and increase the wanted level
- Tablet: use the on-screen UP, DOWN, LEFT, RIGHT, E, and X buttons

The Python game is an original city sandbox and does not use GTA assets or GTA San Andreas maps.

## Android APK

The Android build is a touch-friendly top-down mobile version using Kivy.

1. Open the GitHub repository **Actions** page.
2. Run **Build Android APK**.
3. Download the `Midnight-Hussle-Android` artifact.
4. Extract the `.apk`, copy it to an Android device, and install it.

The APK build workflow is in [build-android.yml](/workspaces/Midnight-Hussle/.github/workflows/build-android.yml).

## Windows tablet `.exe`

The Windows executable is built on GitHub Actions because this Linux environment cannot produce Windows-native binaries.

1. Push this repository to GitHub.
2. Open **Actions** and run **Build Windows Tablet EXE**.
3. Download the `Midnight-Hussle-Windows` artifact.
4. Extract it and run `MidnightHussleTablet.exe`.

To build locally on Windows:

```powershell
python -m pip install -r requirements.txt
pyinstaller --clean MidnightHussleTablet.spec
```

## Roblox prototype

An original Roblox open-world crime sandbox inspired by the city-driving genre.

## Features

- Procedurally assembled neon night city
- Driveable vehicles
- Cash and health state
- Five-level wanted system
- Police pursuers
- Golden-marker mission with cash reward
- Keyboard and Roblox HUD controls

## Run with Rojo

1. Install [Rojo](https://rojo.space/) and a Roblox Studio plugin.
2. Run `rojo serve` from this directory.
3. Connect the plugin and open the generated place.
4. Press Play.

## Controls

- `E`: interact with the mission marker
- `X`: report a crime and raise the wanted level
- Vehicle: enter a vehicle seat and use `W`, `A`, `S`, `D`