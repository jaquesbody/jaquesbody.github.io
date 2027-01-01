---
title: Local AI
layout: about
description: "Private local AI on an 8GB laptop: llama.cpp serving a quantised model, with Open WebUI for chat, local backups and Android sync over Tailscale."
---

# Local AI

**A private local AI workspace on an 8GB laptop, shared with Android over Tailscale.**<br>
January 2027 · solo project · private · running locally

Local AI is my local AI stack. A quantised language model runs on the laptop I already own, using CPU only, and a chat interface on top of it keeps the conversation history in one place. I use it from Omarchy and from my Android phone over Tailscale. It is private infrastructure, not a public app, and there is no public repository.

The constraint is the machine: an Intel Core i5-6200U with 8GB RAM and no dedicated GPU. The point is not to match a cloud model. It is to have a useful assistant that works inside my own network, with no hosted model account and no prompt data leaving the laptop.

## Why it exists

I had a local model running through a small browser-local chat page. It worked, but the history lived in one browser on one machine. Moving to a phone meant starting again, backups were a manual copy, and there was no real account boundary. I wanted one place for local chats, reachable from the devices I already use, without adding a cloud service or a second machine.

The trade-off is deliberate: a small model on old hardware is slower and less capable than the hosted models I use through OpenCode and Routstr. In exchange, the model, the chat database and the backups stay on hardware I control. I use the local stack for private questions and quick drafting, and keep heavier coding work on the stronger tools.

## How it works

Two user services make up the stack. `llama-server` from llama.cpp serves the model through an OpenAI-compatible HTTP API on port 9931. It listens on localhost and the Tailscale address only, never on the LAN or the public internet. Open WebUI runs in a rootless Podman container on port 8081, also published only on the Tailscale address, and points at the local llama.cpp endpoint.

Open WebUI supplies the account, chat interface and shared history. I have one admin account and signup is disabled. Because the history is stored on the laptop rather than in the browser, opening the same address from the phone shows the same chats. The container runs with host networking, a mounted data directory and an environment file with mode 0600. It is pinned to `open-webui:v0.14.3` and started with `--pull=never`, so a normal restart cannot quietly change the version.

Two small shell helpers sit in front of the units. `llm-server` builds the llama-server command, including the model alias, thread limits, ctx size and cache settings. `llm-web` checks both health endpoints, starts whichever service is stopped, waits for them to answer, then opens Open WebUI. An Omarchy bar plugin starts the same pair from the desktop bar.

A timer runs `llama-chat-backup` every ten minutes. It uses `sqlite3 .backup` to take a consistent snapshot of the Open WebUI database into a local backup folder, without stopping the service. The old browser-local chat history is left untouched so I can roll back if needed.

The model is LFM2.5 8B A1B in an IQ2_M quantisation, a 2.6GB file. llama-server runs with one slot, two CPU threads, a 32,768-token context, q8_0 key and value caches and flash attention on. A smaller LFM2.5 2.6B Q4_K_M model is on disk as an alternative, but the 8B model is the one the service runs.

## Tech stack

### Hardware

- Laptop: Intel Core i5-6200U, two cores and four threads, 8GB RAM, Intel HD Graphics 520, CPU inference only.
- Android phone as the second client over Tailscale.

### Host and app

- Omarchy on Arch Linux with systemd user services.
- llama.cpp b13838, commit 1a8720b, `llama-server` with the OpenAI-compatible API.
- Model LFM2.5-8B-A1B-UD-IQ2_M.gguf, IQ2_M at 2.7 bpw, 32,768-token context, q8_0 KV cache, flash attention, two CPU threads, one parallel slot.
- Open WebUI v0.14.3 in rootless Podman, host networking, mounted data directory and a 0600 environment file.
- Tailscale for private access from the laptop and phone. No public port and no LAN exposure.

### Services and automation

- `llm-server` starts llama-server with the model, context and binding settings.
- `llm-web` waits for the health endpoints and opens Open WebUI.
- Omarchy bar plugin for starting the stack from the desktop.
- `llama-chat-backup` and a ten-minute systemd timer for SQLite snapshots.

### Storage and backups

- Open WebUI data in `~/.local/share/open-webui/data`.
- SQLite snapshots in `~/.local/share/open-webui-backups`, taken with `sqlite3 .backup`; the old browser-local history stays in place for rollback.
- One admin account and one passphrase. Storage is unencrypted at rest by choice.

### Build and distribution

- Private local setup. Shell scripts, systemd user units and an Omarchy bar plugin.
- No public repository and no packaged release.

## Problems and decisions

- **Replacing browser-local chat.** The first version kept chats in browser storage. That was simple, but it could not give me shared history across desktop and Android or a clean backup. Open WebUI adds a real database and account layer. The cost is a heavier stack and an unencrypted data store at rest, which I accepted for a private machine behind Tailscale.
- **Rootless Podman, one network path.** Open WebUI runs rootless and binds only to the Tailscale address. llama-server listens on localhost and Tailscale, so the container can reach it on loopback while the LAN sees nothing. Signup is off, community sharing is off, analytics is off and there is one admin account.
- **Stale model IDs.** Browser tabs kept the old full model path after the server moved to a clean alias, which produced `Model not found` 400s. I fixed the alias in `llm-server` and migrated the old IDs in the chat database.
- **Built-in tools were too expensive.** A plain "Hey" could take minutes because Open WebUI injected several thousand tokens of built-in tool schemas into saved-chat prompts. I disabled built-in tools for the local model with `models.default_metadata` and kept manual user memories only, with background review off. Native MCP is configured on llama-server but is not wired into Open WebUI yet.
- **Choosing the machine's limits.** Two CPU threads and a 32k context let the model fit on an 8GB laptop, but generation is slow and only one request runs at a time. Quantising the model makes that possible; the cost is a weaker model than the hosted options.

## Testing

There is no automated test suite for this stack. I tested it by using it:

- Confirmed both services start, answer their health endpoints and survive a restart.
- Opened Open WebUI on desktop and phone, sent chats from both, refreshed and confirmed history synced both ways.
- Checked the model endpoint reports the expected alias, 32k context and one slot.
- Confirmed five manual memories through the Open WebUI API and checked that a backup snapshot was written.
- Verified that signup is disabled and that the services are not listening on the LAN.

What is missing matters: there is no automated restore drill, no model eval set and no automated check on the backup timer. Those are manual checks today.

## Limits and what I'd change

The local model is useful for private questions and light drafting, not for heavy coding or long analysis. The laptop has no GPU, generation is slow, and a 2.7 bpw quantisation of an 8B model will make mistakes that a larger model avoids. The 2.6B model is installed as a fallback but is not currently running.

Security is intentionally simple: one passphrase, one admin account, unencrypted storage at rest and access limited by Tailscale. I have not written a threat model for the stack yet. I would also add a restore test for the SQLite backups and a small eval set so I can compare the local model with a cloud model on one repeated task. Testing four threads and turning off automatic follow-up, tagging and title generation are small tuning experiments for later. Native MCP stays off Open WebUI until a concrete task needs it.
