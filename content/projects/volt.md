---
title: Volt
layout: about
description: "A private, self-hosted games room for up to ten kids: one Node process, a hand-written front end, 57 games and an AI game builder. No accounts, no email, no third party."
---

# Volt

**A private games room for up to ten kids, built at home.**<br>
November 2026 · solo project · private, self-hosted

One link, a handle, a chat and a shelf of games. It runs on an old laptop at home, on the same wifi as the kids who use it.

Volt is a private gaming server, so you can't access it without a code.

<figure class="project-shot"><img src="/projects/volt/shelf.jpg" alt="The Volt shelf: game categories, a Make Your Own Game button and tiles for Scribble, Couchcade, BombParty, Gartic Phone, Skribbl, Codenames, Sketchful and Shell Shockers"></figure>

## Why it exists

Public game sites are full of ads and strangers. Discord is a chat app with games bolted on. A folder of links has no sense of a room. None of them were right for a thirteen-year-old.

Volt needed to feel like somewhere you arrive, not a page you visit. One link, a handle, a chat and a shelf of games, with no accounts, no email signup and no platform in the middle.

<figure class="project-shot"><img src="/projects/volt/avatar.jpg" alt="Choosing an avatar and colour theme in Volt, with no account and no email"></figure>

## How it works

A six-character invite code comes from a mate. It is single use, expires after ten minutes and can be revoked device by device. A pass cookie, HMAC signed, lasts thirty days. A kid scans a QR code or opens the link, picks an avatar, a name and a colour theme, and is in.

The room shows who is active, who is offline and who is playing what. A simple chat bar sits beside the shelf, with a box to suggest the next game. Every tile opens the same shared session with the kid's handle already attached, so there is no second lobby to configure.

Presence and chat run over a WebSocket; everything else is JSON over HTTP. The server prints its LAN and Tailscale addresses at boot, so the same room works at home and from outside.

<figure class="project-shot"><img src="/projects/volt/join.jpg" alt="The join screen: a QR code, a six character code and the time left before it resets"></figure>

## Tech stack

### Hardware

- Laptop: Intel i5-6200U (4 threads), 7.6 GB RAM, 238 GB SanDisk SSD, running Omarchy (Arch based), kernel 7.x.
- Hosted at home on the LAN. Tailscale gives the same room an address from outside. Clients are phones, tablets and laptops in a browser.
- The server runs as a systemd user service, logs to journald and restarts on failure.

### Backend

- Node.js 26.12, no framework. One dependency, `ws` 8.23, because Node has no built-in WebSocket server. Everything else uses built-ins: `http`, `crypto`, `fs`, `path`, `vm` and `child_process`.
- No database. State is JSON and JSONL on disk for scores, suggestions and drafts, with atomic writes.
- Hand-rolled auth: HMAC-signed pass cookies, a separate owner signature, single-use invites with a 10-minute TTL, and per-device revocation.

### Front end

- Hand-written HTML, CSS and JavaScript. No bundler and no build step.
- PWA manifest and icons, self-hosted Inter in woff2, hand-drawn SVG wordmark and favicon.
- WebSocket for presence, chat and the Kurve relay. JSON over HTTP for everything else.
- Dark theme with a violet accent, `#6c4cf1`, and separate layout rules for portrait and landscape.

### Games

- 57 shelf entries. 42 are served by Volt itself; the rest are party games on their own ports (Scribble, Couchcade, BombParty and similar).
- js-dos 6.22 (GPLv2), a self-hosted WASM DOS emulator with 44 MB of shareware and freeware zips. No CDN, and nothing outside shareware and freeware goes in.
- Open source games used unmodified apart from theming and the launch URL: Kurve (MIT), Pong (MIT), HexGL, Sandspiel (WASM), plus chess, pool, mahjong, hanafuda, solitaire, 2048, air hockey and Risk.
- Every tile has a real screenshot, a player count and a note on whether it works on a phone. A game that needs a keyboard is marked desktop only, and a phone that taps it gets told why instead of opening a broken tab.

### Artwork

- Inkscape for the wordmark and icons. Tiles use real screenshots of the real games.

## Make your own game

A short form asks for a name, what the player does, how the game ends and how it is played. The AI turns those answers into a playable game, and it lands on the shelf like every other tile.

<figure class="project-shot"><img src="/projects/volt/make-a-game.jpg" alt="The Make Your Own Game form: name, what you do, how the game ends and how you play it"></figure>

The interesting problem is not generating code. It is not shipping broken code to a child who cannot debug it. A build is a pipeline:

- OpenCode CLI runs in headless mode, driven by a local Node gateway that forwards one request per run.
- Two free catalogues are checked: Numes.ai (OpenRouter compatible) and OpenCode. A model is only used if every price field is exactly zero, it supports tools and it returns text.
- The model runs in a sandbox with no access to the rest of the machine. It is asked for rules, not a whole page, and those rules are spliced into a scaffold that already handles input, resizing, scoring and the phone.
- Validation runs static checks on the assembled page, then a 120-frame headless run against a DOM shim, both inside bubblewrap. Anything that throws is rejected.
- Each attempt has a timeout, models are ordered with fallback, and the whole build has a seven-minute deadline. A model that times out or returns junk is skipped.

One bug I remember: a model wrote a game that never declared the variable the scaffold resets. It ran fine until someone pressed Play again, then threw. The fix asks V8 whether adding the declaration would clash, rather than pattern matching the source, because a mention inside a string or a nested function is not a declaration.

Nothing generated goes live on its own. A draft waits for review, where I can keep it, bin it or send a tweak back. Suggestions from the kids go through the same queue, and a model prepares a patch for me to read before anything changes.

## Testing

`node:test` only. 12 test files and 86 tests cover the game rules, HTTP routes, invites, the review flow, price verification and a sandboxed run of a generated page. The Risk dice tests were flaky until I made the assertion deterministic. A test that fails one run in ten is worse than no test.

## Limits and next steps

It is a home server, not a product. There is one process, no redundancy, and a restart drops live rooms. The free models are slow and inconsistent, and one of them has not returned a usable response yet. The DOS games cannot report a score, so the player says who won. I would rather have the originals and an honest three taps than a clone that lies better.

Next I would split the game maker into its own service, so a build cannot touch the room's process, and replace the file-based state with something that survives two writers.
