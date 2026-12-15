# Project page format

Every project page is a short case study for a future employer or client. Write in first person, keep it concrete, and be honest about trade-offs. Aim for 900 to 1,400 words. Put images next to the section they explain; do not gather them into a gallery.

## Standard order

1. **Header** — H1, a one-line summary, a meta line (date · role · licence · status), then one or two intro paragraphs: what it is, who it is for and the main constraint.
2. **Why it exists** — the problem and the user need, in plain words.
3. **How it works** — the user flow and architecture. If there is a distinctive feature or subsystem, give it its own H2 after this section.
4. **Tech stack** — compact bullets grouped by Hardware, Host and app, Helper or backend, Front end, Storage, Build and distribution. Name versions and say why each dependency exists.
5. **Problems and decisions** — two to five concrete bugs, removed features or trade-offs: what failed and what changed.
6. **Testing** — what is covered and how. If there are no automated tests, say so and say what that costs.
7. **In use** (optional) — real numbers from the live app.
8. **Limits and what I'd change** — honest limits and the next version.

## Rules

- No marketing language, no invented metrics, no claim that is not true of the shipped build.
- Update status and licence in the header whenever they change.
- Keep one screenshot or video beside the text it illustrates.
- A content pass does not change layout, cards or navigation.
- Shorter projects may merge Testing and In use, but keep the order above.
