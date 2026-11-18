## Fonts

Inter is self-hosted. Font files are not committed to this repo.

The deploy workflow fetches them from the pinned Inter release (v4.0) into
static/fonts/ before the Hugo build, so a deployed site never falls back to the
system font:

  - inter-regular.woff2
  - inter-bold.woff2
  - OFL.txt

For a local build, download Inter from https://github.com/rsms/inter/releases and
place inter-regular.woff2 and inter-bold.woff2 in static/fonts/. The folder is
gitignored; Hugo copies it into public/ on every build.
