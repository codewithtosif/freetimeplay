# 🎮 Free Time Play

A lightweight, offline-ready bundle of **20 mobile-friendly HTML5 games** in one app — built as a PWA and packaged as an Android APK using Capacitor.

## Included Games (20)

| Category | Games |
|---|---|
| **Arcade** | Stack Tower, Orbit Switch, Classic Snake, Brick Breaker, Sky Hop, Animal Dash |
| **Puzzle** | Arrow Escape, Animal Merge, 2048, 15 Puzzle |
| **Brain** | Memory Flash, Card Match, Tone Sequence, Quick Math |
| **Board** | Tic Tac Toe (vs AI / 2P), Four in a Row (vs AI / 2P), Minesweeper |
| **Reflex** | Catch the Mouse, Color Catch, Reflex Test |

## Features
- 100% English UI with zero external dependencies
- Light, Dark, and System theme toggle (synced to every game)
- Search, category filters, and **Surprise Me** random launcher
- Persistent high scores & best-score badges on the menu
- Touch, swipe, and keyboard controls with safe-area support
- Android/browser back-button navigation via History API
- Offline support via Service Worker (`sw.js`)

## Android APK Build
Every push to `main` runs `.github/workflows/build-apk.yml`, which bundles the web files with Capacitor, generates Android launcher icons with `make_icons.py`, builds a debug APK, and publishes it to GitHub Releases.
