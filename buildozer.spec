[app]

# (str) Title of your application
title = IQIsland

# (str) Package name — must be unique on the Play Store
package.name = iqisland
package.domain = com.iqisland

# (str) Source code where the main.py lives
source.dir = .

# (list) Source files to include (leave empty to include all)
source.include_exts = py,png,ogg,ttf,json,kv,atlas

# (list) Directories to exclude from the package
source.exclude_dirs = tests, bin, .git, .pytest_cache, __pycache__, firebase_backend, tools, saves, .venv, venv, iqislandenv

# (str) Application versioning (method 1)
version = 0.2.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy==2.3.1

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 23

# (str) Android NDK version to use
#android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
#android.private_storage = True

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a, armeabi-v7a

# (bool) Enables Android auto backup and allows cloud backups of the
# application's data.
android.allow_backup = True

# (str) Icon filename (PNG)
icon.filename = assets/images/ui/logo.png

# (str) Presplash background color
presplash.color = #2E7832

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 1

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# -----------------------------------------------------------------------------
# Release signing
#
# Debug builds are signed automatically with the debug keystore.
# For release/AAB builds, generate a keystore ONCE and keep it out of git:
#
#   keytool -genkey -v -keystore release.keystore \
#       -alias iqisland -keyalg RSA -keysize 2048 -validity 10000
#
# then set in your environment (CI: use repository secrets):
#
#   export BUILDOZER_RELEASE_KEYSTORE=<path>/release.keystore
#   export BUILDOZER_RELEASE_KEYSTORE_PASSWD=...
#   export BUILDOZER_RELEASE_KEYALIAS=iqisland
#   export BUILDOZER_RELEASE_KEYALIAS_PASSWD=...
#
# and uncomment the lines below:
#
#release.keystore = %(here)s/../release.keystore
#release.keyalias = iqisland
#release.keystore.passwd = env:BUILDOZER_RELEASE_KEYSTORE_PASSWD
#release.keyalias.passwd = env:BUILDOZER_RELEASE_KEYALIAS_PASSWD
# -----------------------------------------------------------------------------
