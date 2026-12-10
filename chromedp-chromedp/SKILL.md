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

## Summary
`chromedp` is a faster, native Go library for driving browsers that speak the Chrome DevTools Protocol (CDP). It requires no external WebDriver or Node.js dependencies, communicating directly with Chrome/Chromium via pipes or WebSockets.

## When to use
- End-to-end (E2E) testing of web applications in Go.
- Automated web scraping and data extraction.
- Generating automated screenshots and PDFs of web pages.
- Browser automation tasks requiring high performance and Go integration.

## How to use
Install the package via Go:
```sh
go get -u github.com/chromedp/chromedp
```

Basic usage pattern in Go:
```go
package main

import (
	"context"
	"log"

	"github.com/chromedp/chromedp"
)

func main() {
	// Create context
	ctx, cancel := chromedp.NewContext(context.Background())
	defer cancel()

	// Run tasks
	var res string
	err := chromedp.Run(ctx,
		chromedp.Navigate(`https://pkg.go.dev/github.com/chromedp/chromedp`),
		chromedp.Text(`h1`, &res, chromedp.NodeVisible),
	)
	if err != nil {
		log.Fatal(err)
	}
	log.Printf("Heading: %s", res)
}
```

## Limitations
- Requires a compatible version of Google Chrome or Chromium installed on the host system.
- Requires Go 1.25 or newer.
- Protocol changes in newer Chrome versions may occasionally require `cdproto` updates.