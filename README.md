# PRADIP AI - RIYA

Android AI Assistant Project

App Name: PRADIP AI
AI Character: RIYA
Package Name: raya

## Termux Setup

pkg update -y
pkg install proot-distro git -y
proot-distro login ubuntu

## Project Folder

cd /root/pradip-ai

## APK Build

GitHub Actions:
https://github.com/ps7516665-rgb/raya/actions

## Android Configuration

android.api = 35
android.build_tools_version = 35.0.0
android.skip_update = True
android.ndk = 28c

## APK Download

1. Open GitHub Actions.
2. Select Build PRADIP AI APK.
3. Wait for build success.
4. Download PRADIP-AI-APK artifact.

## Project Files

main.py
riya_voice.py
buildozer.spec
.github/workflows/android.yml
