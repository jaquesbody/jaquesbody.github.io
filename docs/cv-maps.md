# CV maps: vault feed

`/cv/` has three views behind one centred toggle: Skills, Knowledge and Ideas.
All three are rendered from one generated file, `data/cv_maps.json`, using
`layouts/partials/cv-map-pane.html`. The tab labels, titles, graph settings,
items, popup text and legend all come from that file.

## Files

- `data/cv_maps.json`: curated public copy plus generated scores and built
  links. This is the only map data the templates read.
- `scripts/cv_maps.py`: offline generator, Python standard library only. No
  model and no network.
- `layouts/partials/cv-map-pane.html`: one pane renderer shared by all tabs.
- `docs/cv-maps.md`: this file.

## What comes from the vault

For each idea in `data/cv_maps.json`, `sources` lists the vault note paths that
support it. A parked line is addressed as `_parked.md#Entry name`. The public
name, plain summary and required skills stay editorial in `data/cv_maps.json`;
they are never copied straight from private notes.

The generator scans:

- `projects/_ideas/next-level/*.md`
- `projects/_ideas/spitball/**/*.md`
- project `Ideas.md` and `ideas.md` files linked from a source entry
- `_parked.md` entries linked from a source entry
- `projects/_built/` and the site's `content/projects/` pages for built links

Idea distance is no longer a hand-set tier. Each idea gets a corpus score:

    0.55 × source maturity
  + 0.30 × note length (log-scaled, saturates at 250 words)
  + 0.15 × cross-vault mentions (saturates at 6 files)

Source maturity is 1.00 for `next-level`, 0.70 for `spitball` or a project
ideas note, 0.40 for a parked-only entry and 0.65 for other project notes. A
verified built idea scores 1.00. Scores are ranked into three visual bands:
top third `0.95` (outer, brightest), middle third `0.60`, bottom third `0.30`.
Angles remain set in the data so label placement stays deliberate.

## Built ideas

An idea with `"built_project": "Scribio"` is verified against both
`projects/_built/Scribio` in the vault and a `content/projects/` page whose
title is Scribio. Only then does the generator add:

```json
"built": { "name": "Scribio", "url": "/projects/scribio" }
```

The site then draws a solid halo around the cluster and tags the built state
and project link in its popup. A missing vault folder or page is reported as a
warning instead of showing a false link.

## Adding or refreshing material

1. Add or edit the note in the vault.
2. Add the public label, summary, required skills and `sources` to the right
   item in `data/cv_maps.json`. New notes that are not linked are reported as
   unmapped; add deliberately excluded notes to `ignored_sources`.
3. To link a shipped project, add `built_project` and make sure the vault
   `_built` folder and site project page both exist.
4. Regenerate and check:

   ```bash
   python3 scripts/cv_maps.py
   python3 scripts/cv_maps.py --check
   ```

   `--check` writes nothing and exits 1 when the JSON is stale or a source or
   built link is missing. Use `CV_VAULT=/path/to/vault` or `--vault` for a
   different vault location.
5. Preview with `hugo server`, then build and publish the site through the
   normal GitHub Pages workflow. The generator never commits, pushes or edits
   the vault.

Skills and Knowledge stay curated in `data/cv_maps.json` because their public
wording, examples and gap statements are editorial. Their example project
links are checked by the Hugo build; a missing page is a broken link to fix in
the data file.
