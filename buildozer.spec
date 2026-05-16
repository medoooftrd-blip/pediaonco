[app]

title = PédiaOnco
package.name = pediaonco
package.domain = com.pediaonco
source.dir = .
source.main = android/main_android.py
source.include_exts = py,png,jpg,jpeg,ttf,json,txt
version = 1.0.0

requirements = python3,kivy==2.3.1, Pillow

orientation = portrait
osx.python_version = 3
osx.kivy_version = 2.3.1

fullscreen = 0

android.minapi = 21
android.api = 34
android.ndk = 27
android.sdk = 34
android.gradle_dependencies = 'androidx.core:core:1.12.0'
android.enable_androidx = True
android.allow_backup = True
android.keep_screen_on = True
android.wakelock = True
android.window_soft_input_mode = adjustResize

android.archs = arm64-v8a, armeabi-v7a

android.accept_sdk_license = True

android.manifest.intent_filters =

android.add_activities =

android.add_libraries_arsc =

android.add_aars =

android.add_jars =

android.gradle_overwrites =

android.use_libs_repositories = True

ios.codesign.allowed = false

ios.archs = arm64

ios.cache_local = False

ios.kivy_ios_dir = ../kivy-ios

ios.ios_deploy_dir = ../ios-deploy

ios.ios_cmake_dir = ../ios-cmake

presplash.filename = %(source.dir)s/assets/icons/icon_raw.png
icon.filename = %(source.dir)s/assets/icons/icon_raw.png

include_patterns = modules/*.py, quiz/*.py, quiz/*.json, assets/icons/*, assets/images/*, concept_maps/*.py

exclude_patterns = __pycache__/*, *.pyc, .DS_Store, data/*, assets/cours/*

# Specify language files if any
langs = fr

[buildozer]

log_level = 2

warn_on_root = 1

# Path to console on the device when using `adb logcat`
# adb_cmd = adb

# Path to the auto-generated "bundle" folder when using the Xcode project
# xcodecli_cmd = xcodebuild

# Path to the `jar` tool, used to add files to the APK
# jar_cmd = jar

# Android platform to use for ant
# android_platform = android-34
