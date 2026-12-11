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

### 3. Next Weekly UX Audit Checklist
- [ ] Review user's pasted Teacher Progress Report & reflections for any friction points or weak linguistic pillars (<75%).
- [ ] Check if unlocked day is within 7 days of the end of `data/curriculum.json` — if so, generate and push the next week (Week 5+) + new native Kuwaiti MP3 clips via Hamsa (`Mai` `kuw` on `/v3/realtime/tts`).
- [ ] Audit any newly added Kuwaiti phrases for authentic Urban Kuwaiti translations, capitalized syllable-stress `sayIt` guides, and explicit `چ` in `tts` fields.
- [ ] Verify live GitHub Pages HTTP 200 & zero JS syntax errors after every push.

---

## 2026-12-10 — v6 & v7 Native Kuwaiti Pronunciation Overhaul

### 1. Root-Cause Audit of Earlier Broken Pronunciation
- Microsoft `edge-tts` (`ar-KW-FahedNeural` / `ar-KW-NouraNeural`) was empirically audited and retired permanently: it runs an MSA grapheme-to-phoneme backend that mispronounced Kuwaiti `شلونج؟` with a hard `j`, read `ق` as classical `q`, and dropped Kuwaiti letters `چ` and `گ`.
- All girlfriend-input / mic-recording UI was removed per learner direction so the studio stays 100% self-sufficient and focused on the highest-accuracy Kuwaiti translations and native audio.

### 2. Empirical Hamsa Dialect Testing (`v3/realtime/tts`)
- **Voice Disambiguation Catch:** Hamsa's `Hatem` name collides with a Levantine/Egyptian voice in their realtime API (pronouncing `قهوة` as `'ahwe`). Empirical audio verification caught this on our 3-clip stress test before touching production!
- **Winning Native Kuwaiti Configuration:**
  - **Primary Kuwaiti Voice (`112 phrases + partner/host dialogue turns`):** Hamsa **`Mai`** (`dialect: "kuw"`, `/v3/realtime/tts`, `casual: true`, `useNativeEnglish: true`). Empirically verified crisp Kuwaiti hard **`g`** (*GAH-wa*), crisp **`ch`** (*shlo-NICH*, *a-LAYCH*, *CHAAY*), authentic Kuwaiti rhythm, and natural Kuwaiti English loanwords (*il-MAM-sha ZAYN l-is-SKAYT*).
  - **Contrasting Male Dialogue Voice (`You` dialogue turns):** Hamsa **`Faisal`** (`dialect: "qat"`, `/v3/realtime/tts`) — studio-clean Gulf male voice with verified crisp `ch` and hard `g`, giving all 4 dialogues authentic two-speaker male/female conversational chemistry.
  - **Phonetic `tts` Field Precision:** All 23 Kuwaiti `ch` entries in `data/curriculum.json` now use explicit `چ` in `tts` (while preserving standard Kuwaiti `ج` in display `arabic`) so every `-ich`, `چاي`, `باچر`, `چذي`, and `بچم` clip is 100% accurate.

### 3. v7 Studio Audio UX
- Added **Listening Mode (`Kuwaiti Audio → English`)** alongside Speaking & Recognition in Today's SRS session.
- Enabled **1-tap `▶ Listen` + `🐢 0.72× Slow`** across Today SRS cards (with auto-play on reveal), Today's 4 Fresh Unlocks, Kuwaiti Match Sprint, and all 112 Library cards, plus **▶ Play Conversation** with live turn highlighting in Dialogues (cache-busted with `?v=hamsa7`).

