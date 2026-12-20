# Deck source

The source of the story presentation, "Can You Predict How Long People Live?", a
Claude Slides deck. It is kept here so the deck can be rebuilt if the Claude
artifact is ever lost; the artifact is otherwise the working copy.

- `deck.json`: slide order, sections and fonts
- `deck.css`: the shared look (palette, type, cards, footer)
- `slides/<id>.html`: one file per slide; speaker notes are the `<aside>` at the end
- `BLOB_MAP.json`: which chart in `docs/presentation_charts/` each image address stands for

**Keep it in step.** Whenever the deck changes, copy its current files here (ask
Claude to do it as part of the change) before exporting.

**Rebuilding the deck** is in `docs/DISASTER_RECOVERY.md`, section "Presentation".
