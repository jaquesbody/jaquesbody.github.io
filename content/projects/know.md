---
title: Know
layout: about
aliases: ["/projects/privacy-guide/"]
description: "A privacy guide for people who are not technical: what is at stake, what you can do this week, and the tools that give you real control."
---

# Know

**A privacy guide for people who are not technical.**<br>
2026 · solo project · MIT code, CC BY 4.0 content · live guide

Know is a guide that assumes no technical background. Four groups of sections, each one a plain answer to a real question, with progress saved on your own device and nothing sent anywhere.

[**Open Know →**](/know) · [Source on GitHub](https://github.com/jaquesbody/know)

## Why it exists

Most privacy advice is written for people who already understand it. Know is written for the person who has never opened a DNS setting and should not have to learn what one is to make progress.

Each section answers one question and gives steps that can be done now. Progress is kept on the device so the guide does not need an account or a server.

## How it works

- **Getting started** — what is at stake, what you can do, your digital profile and the quick wins.
- **Core privacy** — DNS, VPN, email, messaging, passwords, browser, calendar, cloud, video, office, AI and shopping.
- **Big tech** — Google, Microsoft and Meta, and how to limit their reach across the products you cannot leave.
- **Staying private** — the maintenance that keeps it working after the setup.

Each section has checkboxes. The progress bar and the completion page are stored in `localStorage`, and a first-visit notice says that progress does not leave the browser. A Next Level page and a completion page open after the core sections are worked through. The guide installs as a PWA, with a manifest and a service worker.

## Tech stack

- Hugo static site generator, with vanilla HTML, CSS and JavaScript. No framework and no backend.
- Self-hosted Inter (woff2). No external fonts, CDN or analytics.
- PWA manifest and service worker; progress in `localStorage`.
- Published on GitHub Pages at `jaquesbody.github.io/know`; the build output is written to `docs/`.
- Code and templates are MIT licensed; the guide content is CC BY 4.0.

## Problems and decisions

- **Plain language over completeness.** Every section starts with what a thing is and why it matters before asking for a setting change. If a section needs prior knowledge of DNS, VPN or a browser setting, it is rewritten.
- **No account, no sync.** Progress lives in `localStorage`. There is nothing to sign in to and nothing to leak, but clearing site data clears progress.
- **A static guide can still be a PWA.** The manifest and service worker let Android and desktop browsers install it. There is no server to run and no analytics to report.
- **Content licence is separate.** Code and templates are MIT; the written guide is CC BY 4.0, so the text can be reused with attribution.

## Testing

There are no automated tests in the repository. The check is a clean Hugo build and using the site in a browser. A link and content check is the obvious next test to add.

## Limits and what I'd change

Progress is local to one browser, so it does not follow a reader to another device. The guide is still being extended as providers and settings change. The next work is an automated link check and a Hugo build check, and keeping the written sections current.
