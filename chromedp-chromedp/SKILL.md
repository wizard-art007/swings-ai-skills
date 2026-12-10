---
name: chromedp-chromedp
description: Drive Chrome from Go over the Chrome DevTools Protocol: browser automation, web scraping, testing, screenshots and PDFs. No Node, Selenium or WebDriver.
source: https://github.com/chromedp/chromedp
license: MIT
stars: 13406
language: Go
topics: automation, browser-automation, cdp, chrome, chrome-devtools, chrome-devtools-protocol, chromium, e2e-testing, go, golang, headless, headless-browser, headless-chrome, pdf, scraping, screenshot, testing, web-scraping
saved: 2026-12-10
---

# chromedp/chromedp

Use this skill when the task involves: automation, browser-automation, cdp, chrome, chrome-devtools, chrome-devtools-protocol, chromium, e2e-testing, go, golang.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
Documentation | Installing | Usage | Examples | Remote browser | FAQ | Releases | Contributing Package `chromedp` drives browsers that speak the [Chrome DevTools Protocol][devtools-protocol] from Go. It needs no external driver. [![Unit Tests][chromedp-ci-status]][chromedp-ci] [![Go Reference][goref-chromedp-status]][goref-chromedp] [![Releases][release-status]][releases] [![Discord Discussion][discord-status]][discord] ## Installing Install the package with `go get`. The module needs Go 1.25 or newer. The JSON types come from `github.com/chromedp/cdproto/cdp/jsonv2`. They are aliases of the types of the standard library package `encoding/json/v2` on Go 1.27 and later, or on Go 1.25 and 1.26 with `GOEXPERIMENT=jsonv2`. Otherwise they are aliases of the types of `github.com/go-json-experiment/json`. Version v0.20.0 uses the typed `cdproto` v0.157.8 and has the generic and iterator API. The earlier versions of `cdproto`, v0.157.0, v0.157.1 and v0.157.2, have the old API. ```sh go get -u github.com/chromedp/chromedp ``` The module uses only the Go standard library and `cdproto`. It starts a browser and talks to it through a pipe. Code that needs a websocket is in the package `github.com/chromedp/chromedp/remote`, which has its own WebSocket client. It is part of the same module, so `go get` installs it with the rest. Import it only when you connect to a browser that runs already, when you want the exec allocator to use a websocket, or when you keep the browser open after [...]
