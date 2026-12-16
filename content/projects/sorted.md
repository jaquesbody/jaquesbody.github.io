---
title: Sorted
layout: about
aliases: ["/projects/bill-smart/"]
description: "A local-first finance tracker for desktop, browser and Android: spending, bills and savings on your device. No backend, no cloud, no login."
---

# Sorted

**A local-first finance tracker for desktop, browser and Android.**<br>
2026 · solo project · MIT · shipped

Sorted keeps spending, bills and savings in one dark app. There is no backend, no cloud and no login: the data lives in IndexedDB on the device and leaves only when exported, synced to a destination you choose, or sent to an AI provider you connect.

[**Launch Sorted →**](/sorted) · [Android APK](https://github.com/jaquesbody/sorted/releases/latest) · [Source on GitHub](https://github.com/jaquesbody/sorted)

## Why it exists

Family finance is scattered across receipts, bills and memory. Spending goes untracked, savings targets drift and bills get missed. Sorted is built for use on a phone and a laptop at home, with no account and no server in the middle.

The first version was a browser app. v2 is a rebuild as a Capacitor app for Android and an Electron app for desktop, using the same local data model.

## How it works

- **The tick.** A tick beside a spend entry is what says the money has actually gone. An unticked row is spending recorded but not yet made: it appears under Pending and counts towards no balance, report or history until ticked.
- **Bills.** A paid bill stays in the list with the date it was paid and rolls forward a month. Deleting a repeating bill asks whether to delete this one or every month. Projected future bills are shown as forecasts and have no buttons.
- **Limits.** A monthly ceiling can be set per category. The bar shows the share of the ceiling used, capped categories stay pinned to the Dashboard, and the warning share is chosen in Settings. Last month's leftover or overspend carries into the next month's limit.
- **People.** Spend, bills and goals can be tagged by person. A PIN switches the active person; it is attribution on a shared device, not access control.
- **Reports and export.** Spending, bills and savings can be filtered by all time, month or year, with a forecast, category totals and a who-spent-what chart. Export writes CSV, text or a PDF; the JSON backup is the only format Import reads back.
- **Receipts.** A photo or PDF is read on the device with Tesseract.js and pdf.js. The form is prefilled with title, amount and date for confirmation.
- **AI assistant.** Off until connected in Settings to a local or cloud provider with your own key. Before connecting it shows the full payload that would be sent: every entry, balance, category and person's name. The key stays out of backups, exports and sync.

### Sync

Sync writes one snapshot file, `sorted-sync.json`, and keeps it in step through one of three routes:

- **Syncthing** uses a folder picked with Android's file picker.
- **Cloud** uses a folder in a WebDAV drive you choose. This route is app-only; a browser cannot make the request the drive accepts.
- **Network** uses a host running `tools/sync-host.mjs`, with a Wi-Fi address and a Tailscale address tried in parallel.

Sync runs automatically 1.8 seconds after a change, when returning to the app and every 15 seconds while it is open. Before a snapshot replaces the local copy, the previous copy is kept with a Restore button.

## Screenshots

![Sorted dashboard with total money, what went where, this month's bills and savings, and the monthly trend chart](/projects/sorted/dashboard-dec26.png)

![Bills — paid and upcoming, each counting down to its date](/projects/sorted/bills-dec26.png)

![Spend list with month navigation, filter chips, and the tick that says the money has gone](/projects/sorted/spend-dec26.png)

## Tech stack

- Vanilla HTML, CSS and JavaScript. No framework.
- Electron for the desktop shell, Capacitor for Android, WebView on Android. IndexedDB stores the data; localStorage holds the theme, passcode hash and AI provider settings.
- Zero runtime dependencies in the web app. Tesseract.js and pdf.js are vendored and loaded on demand when a receipt is picked. Capacitor LocalNotifications is the only native plugin.
- Android reminders use inexact alarms, because exact alarms need their own permission and a reminder does not need to land on the minute.
- No service worker in the browser build. There is a web manifest, so Chrome can install the app in its own window, but nothing is cached.
- Build: `npm install` and `npm start` for Electron; `npm run sync:android` and Gradle for Android. The debug signing key is committed and pinned so an update installs over the previous build.

## Problems and decisions

- **Sync is a snapshot, not a record merge.** Deleting an entry erases it outright, with no tombstone. A record-level merge cannot tell a deletion from a row that never existed and would bring deleted rows back. With snapshots, absence travels. The cost is that if two devices change something before either syncs, one set is overwritten; keeping the previous copy makes that recoverable.
- **Proton Drive is read-only for existing files.** Android's DocumentsProvider serves Proton documents read-only, so a file opened from the drive cannot be written back. The Cloud route stores the file in a folder and names Proton as not compatible; Google Drive and OneDrive are common choices, but the first sync is the test.
- **Receipt reading was measured.** Four receipts with known answers were drawn at three tilts and read through the real pipeline. Results reached 12/12 on amounts, titles and dates, up from 10/12 and 9/12 on earlier runs. Images are scaled up before OCR because Tesseract needs text around 30px tall; at 12px decimal points and dates collapse.
- **The Android bundle needed cleaning.** Capacitor copies `docs/` into the Android assets but does not remove files that have gone. `npm run sync:android` wipes the staged bundle first, otherwise every deleted screenshot stays in the APK.

## Testing

`npm test` runs a functional suite, not unit tests. It drives the real UI in headless Chromium, adds accounts, bills and goals, and asserts on what appears. It needs a static server for `docs/` on port 8141 and `chromedriver` on the PATH, and exits non-zero if any check fails. The suite lives in `tools/harness/`, with a README of the traps it has caught.

## Limits and what I'd change

The repository's README and screenshots still describe the pre-2.103 interface. Sync is the main limit: one snapshot file is simple and keeps deletions deleted, but if two devices change something before either syncs, one set is overwritten. The browser build has no service worker, so installing it changes the window and icon, not whether it works offline.

The next pass is a full project audit and a copy and screenshot refresh against the current release.
