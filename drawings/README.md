# Lesson drawings

Every image under `images/` is rendered from a script in `drawings/src/`, at the same path: `drawings/src/stage0/welcome/01_whole_stack.js` makes `images/stage0/welcome/01_whole_stack.png`. The commands, the file format and the style rules are in [CLAUDE.md](../CLAUDE.md), under "Building lessons and drawings".

First time, with Node 22:

```bash
cd drawings
npm ci
npx playwright install chromium-headless-shell
```
