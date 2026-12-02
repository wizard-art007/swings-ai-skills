---
name: appium-appium
description: Cross-platform automation framework for all kinds of apps, built on top of the W3C WebDriver protocol
source: https://github.com/appium/appium
license: Apache-2.0
stars: 22284
language: TypeScript
topics: android, appium, automation, ios, macos, test-automation, webdriver, windows
saved: 2026-12-02
---

# appium/appium

## Summary from README
Cross-platform test automation for native, hybrid, mobile web and desktop apps. Appium is an open-source automation framework that provides [WebDriver](https://www.w3.org/TR/webdriver/)-based automation possibilities for a wide range of different mobile, desktop and IoT platforms. Appium is modular and extensible, and supports multiple programming languages, featuring an ecosystem of drivers, clients, and plugins.

## When to use
Use this skill when the task involves:
- Automating native, hybrid, or mobile web applications on Android and iOS.
- Desktop application test automation on macOS and Windows.
- Interacting with applications using the W3C WebDriver protocol via Appium drivers.
- Executing test automation scripts using existing integration scripts like `appium_simulator.py`.

## How to use
- Ensure the repository and environment dependencies are available via `ensure_repo(skill)`.
- Run or adapt the existing automation helper script:
  ```bash
  python appium_simulator.py
  ```
- Install Appium and necessary drivers via Node.js / npm if setting up a fresh environment:
  ```bash
  npm install -g appium
  appium driver install uiautomator2
  appium driver install xcuitest
  ```

## Limitations
- Requires target platform SDKs and device emulators/simulators (e.g., Android SDK / Xcode) configured in the local environment to execute device-level commands.
- Official support is restricted to the most recent major versions of Appium and its associated ecosystem drivers.
- Sandbox constraints apply; device interaction and execution must comply with system security guard rails.