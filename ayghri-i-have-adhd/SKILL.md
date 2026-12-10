---
name: ayghri-i-have-adhd
description: A skill to stop your coding agent from burying the answer. ADHD-friendly output.
source: https://github.com/ayghri/i-have-adhd
license: MIT
stars: 65808
language: Python
topics: adhd, claude-, claude-code-plugin, claude-skills, developer-tools, productivity
saved: 2026-12-10
---

# ayghri/i-have-adhd

Use this skill when the task involves: adhd, claude-, claude-code-plugin, claude-skills, developer-tools, productivity.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
ADHD-friendly outputs. No ADHD diagnosis needed! 🇬🇧 · 🇨🇳 · 🇪🇸 · 🇸🇦 · 🇫🇷 · 🇧🇷 · 🇷🇺 · 🇮🇩 · 🇩🇪 · 🇯🇵 · 🇮🇷 · 🇹🇷 · 🇻🇳 · 🇰🇷 · 🇹🇭 · 🇲🇲 ## Install Copy/paste into your CLI prompt: ```text Install the i-have-adhd skill/plugin from https://github.com/ayghri/i-have-adhd, refer to the repo's AGENTS.md for instructions. ``` Or 🔗 [check the installation instructions](INSTALL.md). ## What it does A skill for your coding assistant that stops it from burying the answer. Action first. Steps numbered. No "Hope this helps!" [Kacper Rutkiewicz | AI Made Simple](https://youtu.be/NEl8kPWZP_Y) has made a good breakdown of an earlier version of the skill. ## What changes ## Before > Great question! Let me think about this. Your auth flow has a few moving pieces: the middleware, the token verification, and the cookie handling. Looking at `src/auth.ts`, the `verifyToken` function (around lines 42-58) seems to be using an older `jsonwebtoken` API. One approach would be to update the package and rewrite that function. After making the change, you'd want to run the auth tests to confirm nothing breaks. By the way, you might also want to look at your dependency versions overall. Hope this helps! Let me know if you want to dig deeper. ## After > Edit `src/auth.ts:42` to update the token validation. > > 1. Open `src/auth.ts` > 2. Replace `verifyToken` (lines 42–58) with the snippet below > 3. Run `npm test -- auth.spec.ts` > > Next: paste the first failing line if any test fails. ## The rules 10 rules. [...]
