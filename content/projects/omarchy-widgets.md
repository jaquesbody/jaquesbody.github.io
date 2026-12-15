---
title: Omarchy Widgets
layout: about
description: "Homescreen widgets for Omalauncher and Arch Linux: a timesheet, OpenCode usage across machines, and a note inbox for an agent. Written in OWL and published in the widget store."
---

# Omarchy Widgets

**Homescreen widgets for Omalauncher and Arch Linux.**<br>
2026 · solo project · MIT · live in the widget store

Small homescreen widgets written in OWL for [Omalauncher](https://github.com/SimonSchubert/omalauncher), an Android launcher that also runs Arch Linux. They are published in the Omalauncher widget store, with source in `widgets/jaquesbody` of `SimonSchubert/omarchy-widgets`.

[Source on GitHub →](https://github.com/SimonSchubert/omarchy-widgets/tree/main/widgets/jaquesbody)

## Why it exists

Some things are easy to lose track of on a phone and a desktop: the hours and holidays worked, how close OpenCode usage is to its limits across machines, and a note that arrives while doing something else. Each widget puts one of those on the home screen without opening a full app.

## How it works

An Omalauncher widget is a declarative OWL script rendered by the launcher. Each one lives in its own folder with a `widget.owl` file, previews, and a screen list that feeds the store. A tile is a compact view and a gear opens the full screen; what the tile shows is the setting that matters most at a glance.

Each widget keeps its own state on the device. Timesheet writes its hours, holiday allowance and week settings to local storage. opencode burn reads OpenCode's database read-only and keeps its own settings in `~/.config/opencode-burn/`. feed the agent writes a plain text file you can also open in a file manager or a notes app.

## Widgets

{{< widgets >}}

## Tech stack

- OWL, the widget language Omalauncher renders, on Android with Arch Linux under proot.
- Timesheet: local only. No server, no account, no network calls.
- opencode burn reads `~/.local/share/opencode/opencode.db` read-only and handles both schemas OpenCode has used. It polls `models.dev` and `opencode.ai/zen` every two hours, the provider balance endpoint every five minutes, and CoinGecko for the BTC rate every fifteen minutes.
- opencode burn: other machines are linked by SSH host alias. A small reader on each machine is read over SSH every ten minutes, and it reads only that user's `~/.config/opencode/opencode.json` and `~/.routstrd`.
- feed the agent: Python, gawk and coreutils for the folder picker and the phone-path lookup, plus an agent answering two HTTP routes. Version 2.7, MIT.
- Build and distribution: the widget folder is the package. A pull request adds it to the repository, and the store reads the folder's `widget.owl`, `preview.png` and `screens.txt`.

## Problems and decisions

- **OpenCode has no live quota.** The ring is measured against a cap set with the slider, not a limit published by OpenCode, and the free tier is throttled ad hoc. Per-model five-hour limits live in `~/.config/opencode-burn/limits.json`, which the Omarchy bar helper reads too.
- **Other machines are read, not uploaded.** Linking a device uses an SSH host alias and prints a small reader to install there. It reads only that user's own OpenCode config and `~/.routstrd`.
- **The key never appears on a command line.** It lives in OpenCode's config or in `~/.config/opencode-burn/paid.json` (mode 0600), and over SSH it travels on stdin. `curl` takes the `Authorization` header from a 0600 config, so `ps` shows neither. Nothing is uploaded.
- **A note is a file, not a database.** feed the agent gives the note to the agent as the same plain line the phone wrote, so there is no schema to keep in step and no sync service in the middle. The cost is that the agent has to read and write the same folder and the same file name, and the setup screen says so before anything else.
- **feed the agent has no token.** A secret can only be sent to a fixed `https://` host, and the agent runs on your own machine, so the widget calls only the address you set. That puts the rule on you: a LAN or Tailscale address has to stay off the open internet.

## Testing

There is no unit test suite in the widget folders. The repository's GitHub Actions review workflow runs `tools/verify-pr.sh` on pull requests, parses OWL programs with `tools/owl.jar`, and checks declared pacman packages against the Arch repositories. The check is advisory; a code owner still approves the merge. After that the check is the widget on a real phone, on each theme.

## Limits and what I'd change

These are small, single-purpose widgets, and two of them lean on something outside their control: opencode burn on OpenCode's local database schema and provider balance endpoints, feed the agent on the folder and the agent the user configures. Both can break with an update.

Two more folders in the repository, brave-search and routstrd, are small experiments and are not documented here. The next work on the three above is the same for each: a version bump in the store, and screenshots kept current as the interface changes.

## Download Omalauncher

- [Omalauncher on GitHub →](https://github.com/SimonSchubert/omalauncher)
- [Omalauncher on Google Play →](https://play.google.com/store/apps/details?id=dev.omalauncher)
