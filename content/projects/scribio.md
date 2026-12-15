---
title: Scribio
layout: about
description: "Text to speech for an Android phone, built on the phone. Turn a link, PDF, photo, thread or text into audio you can queue, store and export. MIT licensed, no account, no cloud."
---

# Scribio

**Text to speech for an Android phone, built on the phone.**

*December 2026 · solo project · MIT · available in the Omalauncher store*

Scribio turns written text into audio. It takes a link, a PDF, a photograph of a page, a YouTube video with captions, an X post or thread, a DOCX or EPUB, or text you paste in. What comes out is a recording you can play, queue, bookmark and export.

Omalauncher is an Android launcher that also runs a small Arch Linux system. That Linux is where Scribio does its work, and where the app was built: 4 GB of RAM, no systemd, no Android SDK, no second machine. The constraint did more to shape the app than any choice of framework. It is a solo project: interface, helper, packaging and store submission.

## Why it exists

Those long threads, books you download and research articles that gather digital dust. It needed to be simple, quick and familiar to turn them into audio and play them.

Copy, paste, turn written words into quality audio, play.

<video width="320" controls preload="metadata" playsinline style="max-width:100%;height:auto">
  <source src="/projects/scribio/scribio.mp4" type="video/mp4">
  Your browser does not support the video tag. <a href="/projects/scribio/scribio.mp4">Download the clip</a>.
</video>

<div class="widget-shots">
  <img src="/projects/scribio/player.jpg" alt="The Scribio player: a link or file goes in, the audio is generated in the app, and the queue sits below">
  <img src="/projects/scribio/settings.jpg" alt="Scribio settings: voice, natural or offline speech, auto play, scanned PDFs and words to exclude">
  <img src="/projects/scribio/transcript.jpg" alt="Following the text while the audio plays, with the transcript scrolling in time">
</div>

## How it works

Scribio is two programs. An Omalauncher app is one `.owl` file, a declarative script the launcher renders. Layout, state, gestures and animation fit naturally in it. A text pipeline, OCR and audio encoding do not.

The `.owl` file is the interface: 3,100 lines, running at 60 frames per second during a drag or seek, 30 while playing and 12 when idle. The other program is a Python helper of about 2,400 lines, shipped inside the app as a compressed base64 payload. On first launch it unpacks into `~/.local/share/read-aloud/bundle` and runs from there. It declares the system packages it needs, so the launcher can offer a one-tap install when one is missing.

The whole app is one 156 KB file. Installing it takes one tap and never opens a terminal. Playback is the exception to the helper's usual lifecycle: it has to outlive the interface, so mpv runs headless and the helper talks to it over a Unix socket using mpv's JSON IPC.

Fetching is direct. The helper identifies itself as `Scribio/1.0`, asks the site for the page and keeps certificate checks on. Each source has its own problems. HTML goes through trafilatura when present, with a regex fallback. PDFs use poppler's text layer; with OCR on, a scanned PDF is rendered to images and read by Tesseract. A photograph goes through the same OCR, after EXIF rotation and orientation detection, because a page photographed sideways is common. DOCX and EPUB are zip files with markup inside, so the helper reads the XML. YouTube has captions rather than an article, so `yt-dlp` fetches the VTT track and the helper drops the rolling duplicate lines. X serves a login wall to anything without a session, so posts and threads come from FxTwitter's public API.

The text is then cleaned. Running headers and footers are found by looking for lines that repeat across pages. Cookie banners, navigation, page numbers and words broken by hyphenation go. What remains is split into sentences and packed into parts of about 850 characters, always at a sentence boundary. The first part is 380 characters, so playback starts a few seconds after the tap.

Each part is synthesised on its own. That makes progress visible, lets a failed request retry without redoing a book, and gives the player a position finer than a file. The published build has three routes: gTTS for about a hundred languages, espeak-ng as the offline fallback, and any OpenAI-compatible `/audio/speech` endpoint, so a local Kokoro or Piper server works through the same code as a hosted service.

Each part becomes an audio file, its duration measured with `ffprobe`, its text and approximate timings saved beside it. The transcript view is assembled from those files. An export uses the parts as chapter marks. mpv does the audio: the helper starts it without a video window, then sends JSON commands for play, pause, seek, speed and volume. The interface polls state every two seconds, enough for a progress bar and cheap enough to leave running on a phone. Through the launcher's `android.media` bridge it sees what else is playing and pauses that before it starts. Through `android.volume` it sees the output change, so pulling out headphones pauses the book rather than playing it to the room.

A book is a list of parts, not one large file. Memory stays flat and jumps are exact. A damaged part can be rebuilt alone. Export joins them with ffmpeg: an MP3, or AAC in an M4B with the parts written into the chapter table.

The library is one JSON file and a folder per document. A lock file keeps the interface and the worker from writing at once, and writes go through an atomic rename. Keys sit in a separate file with mode 600.

## Tech stack

### Hardware

- Android phone: MediaTek Dimensity 700 (MT6833), 8× ARM64 cores, 4 GB RAM.
- Phone speaker and Bluetooth headphones for playback tests.
- No laptop, emulator or Android SDK in the loop.

### Host and app

- Omalauncher 1.21.0 on Android; owl 29 declarative app language.
- Arch Linux ARM under proot, with no systemd.
- One `.owl` file: 3,129 lines, 386 nodes, 156 KB.
- Declarative UI with sheets, a drag-and-drop queue, searchable lists and a custom SVG icon.
- Adaptive frame rate: 12 fps idle, 30 playing, 60 during drag or seek.

### Helper

- Python 3.14, about 2,400 lines, standard library apart from trafilatura 2.4 and Pillow.
- A detached worker per document, `fcntl` locking, atomic JSON writes, keys stored at mode 600.

### Fetching and extraction

- `urllib` and `ssl` with a named user agent and certificate checks; a relaxed TLS pass and `curl` as fallbacks for awkward servers.
- trafilatura 2.4 with a regex fallback; poppler 26.11 (`pdfinfo`, `pdftotext`, `pdftoppm`).
- Tesseract 5.5.5 with OSD; Pillow for EXIF rotation and scaling; catdoc/antiword for `.doc`; `zipfile` for `.docx` and `.epub`.
- yt-dlp 2025.12.08 for captions; FxTwitter API v2 for X; Google favicon service for icons.

### Speech and audio

- gTTS 2.5.4 (`gtts-cli`, Google Translate's speech endpoint), eSpeak NG 1.52, and OpenAI-compatible `/audio/speech`.
- Optional cleanup of the text before speech through OpenAI, Anthropic, Gemini, OpenRouter, Groq, Mistral, DeepSeek, xAI or OpenCode Zen, with the user's own key.
- Microsoft Edge neural TTS was prototyped and removed before publication.
- mpv 0.42 headless, controlled over JSON IPC on a Unix socket.
- ffmpeg 9.1 and ffprobe; MP3; AAC 64 kbps in M4B with FFmetadata chapters.
- Android media and output state through `android.media` and `android.volume`.

### Build and distribution

- owl-check and `owl.jar` (Java) for structure checks and rendered previews.
- Git, GitHub CLI and bash; GitHub Actions `review.yml` in an Arch Linux container, checking owl structure and that every declared pacman package exists.
- MIT licence; published as `apps/jaquesbody/scribio` in `SimonSchubert/omarchy-widgets`.

## Problems and decisions

- **Reader proxies.** An early version had a chain of reader proxies for sites that refused. I removed it. A refusal is an answer, and the app repeats it in plain words: the site answered 403, it showed a sign-in wall, it gave too little to read.
- **Edge neural voices.** The first build used Edge's neural voices by posing as Edge's Read Aloud extension. The store's reviewer pointed out that this is another client's identity, which the store does not accept. The reviewer was right, and I removed it. The three speech routes above replaced it.
- **One file, a process per action.** One 156 KB file gives a one-tap install and never opens a terminal. The cost is that the helper cannot be updated on its own, and every action that needs it starts a process. That is quick enough for a library of a few dozen documents.
- **A readable library, not SQLite.** SQLite would be the reflex, but there is one writer and a few dozen records, and a file I can read with `cat` is worth more than a schema. There is no server of mine and no analytics: requests go to the page being read, FxTwitter for X links, Google for site icons, and whichever speech or model endpoint is in use.

## Testing

There are no unit tests. Extraction is the part most likely to break when a site changes, and the part a fixture-based suite would cover best. I tested by using the app daily, which found real bugs but is not the same thing.

## In use

The library on my phone holds 29 documents: 21 web pages, four PDFs, one X thread, two pasted texts and a Markdown file. At the time of writing they come to about 790,000 words, or 85 hours of audio. Three of them are books of around 20 hours, or roughly 1,400 parts each. They build unattended.

## Limits and what I'd change

The helper should be a long-running process with a small RPC surface. Starting a Python interpreter for every action is simple and stateless, but it is a cost I can feel. The next version starts with fixture-based tests and a helper that stays running. The rest of the design has held up.
