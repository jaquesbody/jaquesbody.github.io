---
title: Volt
layout: about
description: "A private, self hosted gaming room for up to ten kids: chat with mates, play a selection of games and use AI to build their own. Passcode protected, no accounts, no email, no third party."
---

# Volt

A private, self hosted gaming room for up to ten kids. They can chat with mates, play a selection of games and use AI to build their own. Passcode protected, with no accounts, no email and no third party.

The room is not public. It holds ten children, so there is no link here.

<figure class="project-shot"><img src="/projects/volt/shelf.jpg" alt="The Volt shelf: game categories, a Make Your Own Game button and tiles for Scribble, Couchcade, BombParty, Gartic Phone, Skribbl, Codenames, Sketchful and Shell Shockers"></figure>

## The problem it solved

The kids love their games consoles, phones and computers. They just did not have somewhere private where all of them could hang out, play and chat online, where everyone was in at once. No accounts, no email signup and no platform in the middle. The issue was not a shortage of games, it was having a space they could call their own.

<figure class="project-shot"><img src="/projects/volt/avatar.jpg" alt="Choosing an avatar and colour theme in Volt, with no account and no email"></figure>

## How it works

- **Entry**: a six character code given to them by a mate, good for ten minutes, and a pass cookie for thirty days. A kid scans a QR code or clicks a link, picks an avatar, a name and a colour theme, and they are in.
- **The room**: see who is active, who is offline and who is playing what. A simple chat bar. A selection of browser games across a variety of genres, on desktop and mobile. A suggest box for the game they want next.
- **The games**: every tile opens the same shared session with the kid's handle already on it, so there is no second lobby and nothing more to configure. Single player puzzles, two player board games and multiplayer classics.
- **The host**: an i7 laptop with 16GB of RAM that stays on, running one Node process as a systemd user unit. Tailscale Funnel puts it online without port forwarding. It comes back 14 seconds after a reboot with nobody logged in.

<figure class="project-shot"><img src="/projects/volt/join.jpg" alt="The join screen: a QR code, a six character code and the time left before it resets"></figure>

## Make your own game

A short form asks for a name, what you do, how the game ends and how you play it. AI turns the answers into a playable game, and it lands on the shelf like every other tile.

<figure class="project-shot"><img src="/projects/volt/make-a-game.jpg" alt="The Make Your Own Game form: name, what you do, how the game ends and how you play it"></figure>

## What it taught

The hard part was not the games. It was making a room a parent can leave running and a kid can enter without help.

One process, Node built-ins only, zero dependencies. Presence and chat live in memory and stream down over Server-Sent Events; messages go up over fetch. Results are the only thing written to disk, and a game reports an outcome rather than its own points, so no game can inflate itself.

The security decision that mattered: guard the room, not the files. Chat and presence answer 401 without a pass. The game files do not, because a pass that expires mid-game would bounce a kid out of something that was working.

Stability came from removing choices. Every game is a folder on Volt's own origin, not a separate server with a port. One thing to start, one thing to keep alive, and a reboot that needs nobody at the keyboard.

The game maker is the same idea applied to AI. The kid picks one of six kinds of play, one of four endings and the controls, and the model fills in the rest. The constraint is the point: it gives the model a small, testable job and gives the kid a game that still launches like every other tile.
