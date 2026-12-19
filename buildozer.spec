[app]
title = Midnight Hussle
package.name = midnight_hussle
package.domain = org.midnighthussle
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
source.exclude_dirs = .git,.github,__pycache__,src
source.exclude_patterns = desktop_main.py,MidnightHussleTablet.spec,default.project.json
version = 1.0.0
requirements = python3,kivy
orientation = landscape
fullscreen = 1
android.permissions = INTERNET
android.api = 35
android.minapi = 24
android.build_tools_version = 35.0.0
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
