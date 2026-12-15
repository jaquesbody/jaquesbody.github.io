---
title: Omarchy Widgets
layout: about
description: "Homescreen widgets for Omalauncher and Arch Linux: timesheet tracking and OpenCode usage, written in OWL and published in the widget store."
---

# Omarchy Widgets

**Homescreen widgets for Omalauncher and Arch Linux.**<br>
2026 · solo project · live in the widget store

Small homescreen widgets written in OWL for [Omalauncher](https://github.com/SimonSchubert/omalauncher), an Android launcher that also runs Arch Linux. They are published in the Omalauncher widget store, with source in `widgets/jaquesbody` of `SimonSchubert/omarchy-widgets`.

[Source on GitHub →](https://github.com/SimonSchubert/omarchy-widgets/tree/main/widgets/jaquesbody)

## Why it exists

Two things are easy to lose track of on a phone and a desktop: how many hours and holidays have been worked and accrued, and how close OpenCode usage is to its limits across machines. Each widget puts one of those on the home screen without opening a full app.

## How it works

An Omalauncher widget is a declarative OWL script rendered by the launcher. Each one lives in its own folder with a `widget.owl` file, previews and a screen list. The timesheet keeps its own hours, holiday balance and week settings on the device. opencode burn reads OpenCode's local SQLite database in read-only mode, keeps its own cap and settings in `~/.config/opencode-burn/`, and reads linked machines over SSH.

## Widgets

<div class="widget-sections">
<details class="widget-section">
<summary>
  <img class="widget-section__thumb" src="/projects/omarchy-widgets/timesheet-widget.jpg" alt="Timesheet widget preview">
  <span class="widget-section__text">
    <span class="widget-section__title">TIMESHEET</span>
    <span class="widget-section__sub">record when you work, track your holidays and time you accrue</span>
  </span>
</summary>

- Clock in and out, set default start and finish times, and set a lunch break. Timings can be changed on the home screen or edited later.
- Track hours worked, holiday balance and time accrued over the week, and project the week ahead.
- Set the average working week, Saturday and Sunday hours, lunch break and holiday allowance in settings.

**Source:** [widgets/jaquesbody/timesheet on GitHub →](https://github.com/SimonSchubert/omarchy-widgets/tree/main/widgets/jaquesbody/timesheet)

<div class="widget-shots">
  <img src="/projects/omarchy-widgets/timesheet-widget.jpg" alt="TIMESHEET widget showing hours worked, holiday balance and the projected week">
  <img src="/projects/omarchy-widgets/timesheet-week.jpg" alt="TIMESHEET week view with editable start and finish times for each day">
  <img src="/projects/omarchy-widgets/timesheet-settings.jpg" alt="TIMESHEET settings for the average week, lunch break and holiday allowance">
</div>

</details>

<details class="widget-section">
<summary>
  <img class="widget-section__thumb" src="/projects/omarchy-widgets/opencode-burn-widget.jpg" alt="opencode burn widget preview">
  <span class="widget-section__text">
    <span class="widget-section__title">opencode burn</span>
    <span class="widget-section__sub">at a glance see how your opencode usage is going across multiple devices</span>
  </span>
</summary>

- A 2×2 tile showing today's requests, the rolling five-hour window and paid model usage, with a verdict and a FREE / $ meter switch.
- Per-model requests and tokens, a chart split by machine, and paid balance and spend over 24h, 7d, 30d or all time. The balance can be shown in sats or in GBP, USD or EUR.
- Three notifications: free daily, free window and paid low. The meter switch does not move sessions or change OpenCode's config.

**Source:** [widgets/jaquesbody/opencode-burn on GitHub →](https://github.com/SimonSchubert/omarchy-widgets/tree/main/widgets/jaquesbody/opencode-burn)

<div class="widget-shots">
  <img src="/projects/omarchy-widgets/opencode-burn-widget.jpg" alt="opencode burn widget showing 98% usage and a slow down prompt">
  <img src="/projects/omarchy-widgets/opencode-burn-overview.jpg" alt="opencode burn overview with requests used, 5-hour limits and per-model usage">
  <img src="/projects/omarchy-widgets/opencode-burn-devices.jpg" alt="opencode burn device pairing screen">
  <img class="wide" src="/projects/omarchy-widgets/opencode-burn-desktop.png" alt="opencode burn widget on the Omarchy desktop bar">
</div>

</details>
</div>

## Tech stack

- OWL declarative widget language for Omalauncher on Android with Arch Linux under proot.
- Timesheet is a local widget with no server and no account.
- opencode burn reads `~/.local/share/opencode/opencode.db` read-only and handles both schemas OpenCode has used. It polls `models.dev` and `opencode.ai/zen` every two hours, the provider balance endpoint every five minutes, and CoinGecko for the BTC rate every fifteen minutes.
- Other machines are linked by SSH host alias. A small reader on each machine is read over SSH every ten minutes; it reads only that user's `~/.config/opencode/opencode.json` and `~/.routstrd`.
- The provider key lives in OpenCode's config or in `~/.config/opencode-burn/paid.json` (mode 0600), and over SSH it travels on stdin. `curl` takes the `Authorization` header from a 0600 config, so `ps` shows neither. Nothing is uploaded.

## Problems and decisions

- **OpenCode has no live quota.** The ring is measured against a cap set with the slider, not a limit published by OpenCode. Per-model five-hour limits live in `~/.config/opencode-burn/limits.json`, which the Omarchy bar helper reads too.
- **Other machines are read, not uploaded.** Linking a device uses an SSH host alias and prints a small reader to install there. It reads only that user's own OpenCode config and `~/.routstrd`.
- **The key never appears on a command line.** It goes to scripts in a 0600 file, and over SSH it travels on stdin. The only requests are the model catalogue, the BTC rate, the balance endpoint and the SSH reads. The connect button is the only write to OpenCode's config, and there is no model switching.
- **The free meter is not a promise.** OpenCode's free tier is throttled ad hoc, so the ring shows what the user told it to measure against.

## Testing

There is no unit test suite in the widget folders. The repository's GitHub Actions review workflow runs `tools/verify-pr.sh` on pull requests, parses OWL programs with `tools/owl.jar` and checks declared pacman packages against the Arch repositories. The check is advisory; a code owner still approves the merge.

## Limits and what I'd change

These are small, single-purpose widgets. opencode burn depends on OpenCode's local database schema and provider balance endpoints, both of which can change. The page covers the two widgets with full write-ups and screenshots; the repository holds the current set. The next work is to document the remaining widgets.

## Download Omalauncher

- [Omalauncher on GitHub →](https://github.com/SimonSchubert/omalauncher)
- [Omalauncher on Google Play →](https://play.google.com/store/apps/details?id=dev.omalauncher)
