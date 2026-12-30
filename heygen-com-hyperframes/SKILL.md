---
name: heygen-com-hyperframes
description: Open-source AI video editor: edit your footage, create and remake any video with Claude Code, Codex or HyperFrames Studio app. Write HTML, render MP4. By HeyGen.
source: https://github.com/heygen-com/hyperframes
license: Apache-2.0
stars: 116525
language: TypeScript
topics: agent-skills, ai, ai-agents, ai-video, ai-video-editor, animation, claude-code, ffmpeg, gsap, html, html-to-video, mcp, motion-graphics, puppeteer, remotion-alternative, rendering, typescript, video-editing, video-editor, video-generation
saved: 2026-12-30
---

# heygen-com/hyperframes

## Summary
HyperFrames is HeyGen's open-source AI video editor and rendering framework designed for developers and AI agents. It converts HTML, CSS, JavaScript, media, and seekable animations into deterministic MP4 videos without requiring React.

## When to use
- Programmatically generating and rendering MP4 videos using HTML, CSS, and JS/GSAP animations.
- Building AI-driven video generation, editing, and remaking pipelines within developer tools or agent workflows.
- Automating motion graphics, video captions, and browser-based rendering via Puppeteer and FFmpeg.

## How to use
Run the existing simulation script to test the skill environment:
```bash
python3 hyperframes_sim.py
```

Typical programmatic usage patterns involve:
1. Writing the video layout and animations in HTML/CSS/JS.
2. Invoking the HyperFrames CLI or API to control playback timing and seekable frames.
3. Rendering the output into a deterministic MP4 file using Puppeteer and FFmpeg.

## Limitations
- Requires a functional Node.js runtime, Puppeteer dependencies, and FFmpeg installed on the host system for rendering.
- Complex browser-based animations must be fully deterministic and seekable to ensure correct frame capture during rendering.
- Runs within sandbox limitations; external cloud rendering services require valid API tokens or local execution limits apply.