# Design, UX & Pedagogy Reflection Log — Kuwaiti Q8 Studio

This living log tracks **why** we make every product, UX, and second-language-acquisition decision—reviewed every week during our Sunday cron refresh.

---

## 2026-12-10 — v3 Architecture & Use-Case Review

### 1. Mobile Ergonomics & Performance Decisions
- **Click-to-Load YouTube Embeds (`youtube-nocookie.com`):** Loading 6 YouTube iframes on page boot would burn ~8 MB and lag on mobile Safari/Chrome. Rendering lightweight thumbnails that swap to embedded players on tap keeps initial load fast while delivering full in-app video immersion.
- **External `audio/*.mp3` + `data/curriculum.json`:** Moving away from Base64-in-HTML reduced `index.html` from 882 KB to ~35 KB—instant loads on 4G and trivial weekly content pushes.
- **6-Tab Single-Row Scrollable Strip:** Keeps every core workflow (*Today*, *Games & Test*, *Watch & Immerse*, *Dialogues*, *Library*, *Progress & Rewards*) one thumb-tap away without hamburger menus or deep nesting.

### 2. Pedagogy & Adaptive Weakness Engine Decisions
- **Why 6 Explicit Linguistic Pillars?** Complete beginners learning Kuwaiti Arabic consistently hit 3 structural bottlenecks: (1) feminine `-ich` vs. masculine `-ak`, (2) consonant shifts (`q → g`, `k → ch`, `j → y`), and (3) `mā` (verb) vs. `mū` (noun/adj) negation. Tracking accuracy across 6 pillars—and automatically surfacing a **5-Card Focus Drill** whenever any pillar drops below 75%—turns passive flashcards into an adaptive tutor.
- **Multi-Modal Learning Loop:** Combining **SM-2 speaking recall** + **pure audio ear-match** + **chunk assembly** + **multi-voice dialogues** + **real YouTube/Netflix immersion** satisfies all four of Paul Nation's Strands inside a 15–20 minute daily budget.
- **Daily 15-Second Self-Reflection:** Capturing 1 daily win + 1 UX/topic friction point builds metacognitive retention AND feeds concrete product feedback into our weekly Sunday site refresh.

### 3. Next Weekly UX Audit Checklist (For Sunday Cron Refresh)
- [ ] Review user's pasted Teacher Progress Report & reflections for any friction points or weak linguistic pillars (<75%).
- [ ] Check if unlocked day is within 7 days of the end of `data/curriculum.json` — if so, generate and push the next week (Week 5+) + new Kuwaiti neural MP3 clips!
- [ ] Add any girlfriend-taught phrases into `data/curriculum.json` with freshly synthesized `ar-KW-FahedNeural` audio.
- [ ] Verify live GitHub Pages HTTP 200 & zero JS syntax errors after every push.
