---
name: deepseek-ai-deepseek-harness
description: DeepSeek Harness: Everything is a Plugin.
source: https://github.com/deepseek-ai/deepseek-harness
license: MIT
stars: 301188
language: TypeScript
topics: ai-agents, cordis, dsh, dsh-plugin
saved: 2026-12-28
---

# deepseek-ai/deepseek-harness

## Summary from README
DeepSeek Harness (`dsh`) is an open-source agent harness developed by [DeepSeek AI](https://deepseek.com). It is built on an **everything-is-a-plugin** architecture and powered by [Cordis](https://github.com/cordiverse/cordis), whose design is described in [_A Programming Paradigm for Spatiotemporal Composability_](https://arxiv.org/abs/2608.25512). Documentation: [https://deepseek-harness.github.io/deepseek-harness/](https://deepseek-harness.github.io/deepseek-harness/).

## When to use
Use this skill when the task involves:
- Designing, extending, or integrating AI agents using the DeepSeek Harness (`dsh`) architecture.
- Developing or configuring plugins for `dsh` using the Cordis framework (`dsh-plugin`, `cordis`).
- Running or testing local instances of the DeepSeek Harness Web UI and CLI workflows.

## How to use
- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

### Run from `npm`
Install `Node.js`, then run:
```sh
npx @deepseek-ai/dsh web
```
The command starts the Web UI at `http://127.0.0.1:3080` by default and opens it in the default browser for a local launch. Pass `--no-open` to run the server without opening a browser.

### Run from source
To run from a repository checkout:
```sh
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install
pnpm run build
pnpm dsh web
```
`pnpm run build` prepares the repository artifacts, and `pnpm dsh web` uses those built artifacts.

### Simulation scripts
- Use existing sandbox scripts such as `dsh_harness_sim.py` to validate harness integrations and test automation flows safely.

## Limitations
- The project is in **developer preview** and iterating rapidly; compatibility-breaking changes are expected.
- Review the upstream `SAFETY.md` before executing agent plugins or running services in production environments.
- Execution requires a secure sandbox environment when evaluating untrusted agent code or plugins.