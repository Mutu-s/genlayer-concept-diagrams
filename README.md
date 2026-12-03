# GenLayer concept diagrams

Theme-aware SVG visual aids that explain the hard-to-picture parts of GenLayer
Intelligent Contracts. Each is a standalone `.svg` in [`svg/`](svg) that embeds its
own stylesheet with a `prefers-color-scheme` block, so the **same file reads on a
light or a dark background** — drop it straight into a README, the docs, or a
slide. They were made to go with the
[Intelligent Contracts Handbook](https://github.com/Mutu-s/genlayer-ic-handbook).

Open [`index.html`](index.html) for the gallery, or embed an individual diagram:

```html
<img src="svg/03-security-boundary.svg" alt="The LLM extracts, the contract computes">
```

## The diagrams

| File | What it shows |
|---|---|
| [`01-consensus-optimistic-democracy.svg`](svg/01-consensus-optimistic-democracy.svg) | How a non-deterministic result reaches consensus: leader proposes → validators re-derive & vote → appeal on disagreement. |
| [`02-transaction-lifecycle.svg`](svg/02-transaction-lifecycle.svg) | Where the web + LLM work happens vs. where the money math happens, inside one write transaction. |
| [`03-security-boundary.svg`](svg/03-security-boundary.svg) | The key picture: the model only emits a small label; the contract owns every decision and number. |
| [`04-fee-anatomy.svg`](svg/04-fee-anatomy.svg) | What a fee quote is made of, and why it is an upper bound, not the settled cost. |
| [`05-security-decision-tree.svg`](svg/05-security-decision-tree.svg) | A checklist to walk every judgment in your contract down before shipping. |

## Regenerate

The diagrams are generated from one script (standard library only), so they stay
consistent and are easy to tweak:

```bash
python3 build_diagrams.py     # writes svg/*.svg and index.html
```

Edit the layout in `build_diagrams.py` and re-run; the shared stylesheet keeps
colors, fonts, and both themes consistent across every diagram.

## License

MIT (see [LICENSE](LICENSE)). Reuse and adapt them freely, with or without credit.
