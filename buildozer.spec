[app]
title = FINANCEIRO IA
package.name = financeiroia
package.domain = br.com.financeiroia
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.permissions =
android.api = _target
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.debug_artifact = apk
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
