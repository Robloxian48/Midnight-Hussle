from kivy.utils import platform


if platform == "android":
    import android_main

    android_main.MidnightApp().run()
else:
    import runpy

    runpy.run_path("desktop_main.py", run_name="__main__")
