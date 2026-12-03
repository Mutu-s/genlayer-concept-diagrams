#!/usr/bin/env python3
"""Generate a set of theme-aware SVG diagrams for GenLayer concepts into svg/.
Standard library only. Each SVG embeds a stylesheet with a prefers-color-scheme
block, so the same file is legible on a light or a dark background (GitHub,
docs, slides). Re-run to regenerate:

    python3 build_diagrams.py
"""
import html
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg")

# Shared stylesheet: semantic classes, both themes. Colors are chosen for AA
# contrast on each background. "det" = deterministic/safe (green), "nd" =
# non-deterministic/untrusted (amber), "danger" (red), "accent" (blue).
STYLE = """
<style>
  .bg { fill: #ffffff; }
  text { font-family: -apple-system, 'Segoe UI', Roboto, sans-serif; fill: #1a1a1a; }
  .title { font-size: 20px; font-weight: 700; }
  .sub { font-size: 12px; fill: #666; }
  .box { fill: #f5f7fb; stroke: #c7d0e0; stroke-width: 1.5; }
  .box-accent { fill: #e9efff; stroke: #3b5bdb; stroke-width: 1.5; }
  .box-det { fill: #e8f6ec; stroke: #2f9e44; stroke-width: 1.5; }
  .box-nd  { fill: #fff3e0; stroke: #e8820c; stroke-width: 1.5; }
  .box-danger { fill: #ffecec; stroke: #e03131; stroke-width: 1.5; }
  .lbl { font-size: 14px; font-weight: 600; }
  .lbl2 { font-size: 12px; fill: #555; }
  .edge { stroke: #8a93a6; stroke-width: 1.8; fill: none; }
  .edge-lbl { font-size: 11px; fill: #555; }
  .zone { fill: none; stroke-dasharray: 5 4; stroke-width: 1.3; }
  .zone-safe { stroke: #2f9e44; }
  .zone-danger { stroke: #e03131; }
  .diamond { fill: #fff8e6; stroke: #e8820c; stroke-width: 1.5; }
  @media (prefers-color-scheme: dark) {
    .bg { fill: #16181c; }
    text { fill: #e8e8e8; }
    .sub { fill: #9aa0a6; } .lbl2 { fill: #aab0b8; } .edge-lbl { fill: #aab0b8; }
    .box { fill: #22262e; stroke: #3a4454; }
    .box-accent { fill: #20283f; stroke: #7f9bff; }
    .box-det { fill: #16281c; stroke: #51cf66; }
    .box-nd  { fill: #2a2113; stroke: #ffa94d; }
    .box-danger { fill: #2a1618; stroke: #ff6b6b; }
    .edge { stroke: #71798c; }
    .diamond { fill: #2a2113; stroke: #ffa94d; }
  }
</style>
<defs>
  <marker id="arw" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L7,3 L0,6 Z" fill="#8a93a6"/>
  </marker>
</defs>
"""


def esc(s):
    return html.escape(str(s))


def svg(w, h, body, title, sub=""):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img" aria-label="{esc(title)}">')
    t = f'<rect class="bg" x="0" y="0" width="{w}" height="{h}"/>'
    t += f'<text class="title" x="28" y="40">{esc(title)}</text>'
    if sub:
        t += f'<text class="sub" x="28" y="60">{esc(sub)}</text>'
    return head + STYLE + t + body + "</svg>"


def box(x, y, w, h, lbl, sub="", cls="box", r=10):
    out = f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
    lines = lbl.split("\n")
    cy = y + h / 2 - (len(lines) - 1) * 9 - (6 if sub else 0)
    for ln in lines:
        out += f'<text class="lbl" x="{x+w/2}" y="{cy+5}" text-anchor="middle">{esc(ln)}</text>'
        cy += 18
    if sub:
        for sln in sub.split("\n"):
            out += f'<text class="lbl2" x="{x+w/2}" y="{cy+5}" text-anchor="middle">{esc(sln)}</text>'
            cy += 15
    return out


def diamond(cx, cy, w, h, lbl):
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    out = f'<polygon class="diamond" points="{pts}"/>'
    lines = lbl.split("\n")
    ty = cy - (len(lines) - 1) * 9
    for ln in lines:
        out += f'<text class="lbl" x="{cx}" y="{ty+4}" text-anchor="middle">{esc(ln)}</text>'
        ty += 18
    return out


def edge(x1, y1, x2, y2, lbl="", mid=None, dashed=False):
    d = ' stroke-dasharray="5 4"' if dashed else ""
    out = f'<path class="edge" d="M{x1},{y1} L{x2},{y2}" marker-end="url(#arw)"{d}/>'
    if lbl:
        mx, my = (mid if mid else ((x1 + x2) / 2, (y1 + y2) / 2 - 6))
        out += f'<text class="edge-lbl" x="{mx}" y="{my}" text-anchor="middle">{esc(lbl)}</text>'
    return out


def elbow(x1, y1, x2, y2, lbl=""):
    """Right-angle connector (horizontal then vertical)."""
    out = f'<path class="edge" d="M{x1},{y1} L{x2},{y1} L{x2},{y2}" marker-end="url(#arw)"/>'
    if lbl:
        out += f'<text class="edge-lbl" x="{(x1+x2)/2}" y="{y1-6}" text-anchor="middle">{esc(lbl)}</text>'
    return out


# --- D1: Optimistic Democracy consensus -------------------------------------
def d1():
    b = ""
    b += box(28, 90, 180, 70, "Leader", "runs the non-deterministic\nblock, proposes a result", "box-accent")
    b += edge(208, 125, 268, 125, "result")
    b += box(268, 90, 190, 70, "Validators", "each re-derive and vote\nagree / disagree", "box")
    b += edge(458, 125, 518, 125)
    b += diamond(600, 125, 150, 90, "majority\nagree?")
    b += edge(675, 125, 745, 125, "yes")
    b += box(745, 90, 165, 70, "Accepted", "result finalized\non chain", "box-det")
    # no -> appeal/rotate, loop back to leader
    b += f'<path class="edge" d="M600,170 L600,250 L118,250 L118,160" marker-end="url(#arw)"/>'
    b += '<text class="edge-lbl" x="360" y="244" text-anchor="middle">no → appeal: rotate leader, new round</text>'
    return svg(940, 290, b,
               "GenLayer consensus: Optimistic Democracy",
               "A leader proposes a result; validators independently check it. Disagreement triggers an appeal and a new round.")


# --- D2: transaction lifecycle (det vs non-det) -----------------------------
def d2():
    b = ""
    b += '<text class="sub" x="28" y="92">NON-DETERMINISTIC  (mocked in tests, real on chain)</text>'
    # top lane, left -> right
    b += box(28, 102, 150, 64, "submit tx", "a @public.write call", "box")
    b += edge(178, 134, 210, 134)
    b += box(210, 102, 170, 64, "web.render(url)", "fetch evidence page", "box-nd")
    b += edge(380, 134, 412, 134)
    b += box(412, 102, 180, 64, "exec_prompt(...)", "model returns a label", "box-nd")
    # hand-off down
    b += edge(502, 166, 502, 288, "run_nondet → the agreed label")
    b += '<text class="sub" x="28" y="280">DETERMINISTIC  (reproducible; all money math here)</text>'
    # bottom lane, right -> left
    b += box(412, 290, 180, 64, "contract computes", "outcome + payout", "box-det")
    b += edge(412, 322, 382, 322)
    b += box(212, 290, 170, 64, "store result", "state update", "box-det")
    b += edge(212, 322, 180, 322)
    b += box(28, 290, 152, 64, "consensus & finalize", "validators agreed", "box-accent")
    return svg(940, 392, b,
               "Transaction lifecycle: the deterministic / non-deterministic split",
               "The model reads the messy world; everything money-relevant is computed in deterministic code.")


# --- D3: the LLM-extracts / contract-computes boundary ----------------------
def d3():
    b = ""
    # untrusted zone
    b += '<rect class="zone zone-danger" x="22" y="78" width="420" height="210" rx="12"/>'
    b += '<text class="sub" x="38" y="98">UNTRUSTED (attacker-controlled input + model)</text>'
    b += box(44, 118, 170, 70, "web page", "may contain a\nprompt injection", "box-danger")
    b += edge(214, 153, 262, 153)
    b += box(262, 118, 160, 70, "LLM judge", "hardened prompt:\n'ignore instructions'", "box-nd")
    b += box(44, 210, 378, 60, 'returns ONLY a label', 'supports ∈ { yes, no, unclear } — never an amount', "box-nd")
    b += edge(262, 240, 232, 240)
    b += edge(214, 188, 214, 210)
    # trust boundary
    b += '<line class="edge" x1="462" y1="108" x2="462" y2="292" stroke-dasharray="6 5"/>'
    b += '<text class="edge-lbl" x="462" y="312" text-anchor="middle">trust boundary</text>'
    # safe zone
    b += '<rect class="zone zone-safe" x="482" y="78" width="430" height="210" rx="12"/>'
    b += '<text class="sub" x="498" y="98">CONTRACT (deterministic, verifiable)</text>'
    b += edge(442, 240, 520, 185)
    b += box(520, 118, 180, 70, "map label → outcome", "YES / NO / UNRESOLVED", "box-det")
    b += edge(700, 153, 740, 153)
    b += box(740, 118, 150, 70, "compute payout", "from counts &\nfixed constants", "box-det")
    b += box(520, 210, 370, 60, "allow-list the source · validators re-derive",
             "the four rules live on this side of the line", "box-det")
    return svg(940, 338, b,
               "The security boundary: the LLM extracts, the contract computes",
               "The model may only emit a small label; the contract owns every decision and every number.")


# --- D4: fee anatomy --------------------------------------------------------
def d4():
    b = ""
    b += box(28, 86, 250, 70, "work", "Σ attempts × (L + size × V)\n× price ceiling", "box")
    b += edge(278, 121, 330, 121, "+")
    b += box(330, 86, 200, 70, "appeal reserve", "× 1.5 of the work", "box")
    b += edge(530, 121, 582, 121, "+")
    b += box(582, 86, 200, 70, "execution budget", "per round × leader rounds", "box")
    b += edge(405, 156, 405, 206, "= quoted feeValue (an upper bound; unused is refunded)")
    b += box(230, 206, 360, 56, "+ 15% overlay", "split 1/3 DAO · 2/3 developer", "box-accent")
    b += '<text class="lbl2" x="28" y="300">On Bradbury GENPerTimeUnit = 1 wei, so the modelled time-unit fees are tiny; 7 tx + 3 appeals netted 0.000292 GEN, mostly EVM gas.</text>'
    return svg(940, 330, b,
               "Anatomy of a transaction fee quote",
               "What estimateTransactionFees adds up — and why the quote is an upper bound, not the settled cost.")


# --- D5: security decision tree ---------------------------------------------
def d5():
    b = ""
    b += diamond(180, 120, 300, 90, "Does model output set\nan amount / the outcome?")
    b += edge(330, 120, 430, 120, "yes")
    b += box(430, 84, 230, 72, "REDESIGN", "return a small label;\ncompute in the contract", "box-danger")
    b += edge(180, 165, 180, 215, "no")
    b += diamond(180, 260, 300, 90, "Is the evidence source\nallow-listed in the contract?")
    b += edge(330, 260, 430, 260, "no")
    b += box(430, 229, 230, 62, "REJECT before the model", "check the host first", "box-danger")
    b += edge(180, 305, 180, 355, "yes")
    b += diamond(180, 400, 300, 90, "Does the validator\nre-derive & compare?")
    b += edge(330, 400, 430, 400, "no")
    b += box(430, 369, 230, 62, "FIX the validator", "a rubber-stamp = no check", "box-danger")
    b += edge(180, 445, 180, 495, "yes")
    b += box(60, 495, 240, 56, "SHIP IT", "hardened prompt + attack tests", "box-det")
    ann = ['Every "yes" straight down', "the spine is one of the", "four security rules", "from chapter 4 of the", "handbook."]
    for i, a in enumerate(ann):
        b += f'<text class="lbl2" x="700" y="{250+i*19}">{esc(a)}</text>'
    return svg(940, 580, b,
               "Should the model decide this? — a contract-author checklist",
               "Walk every judgment in your contract down this spine before you ship.")


CAPTIONS = {
    "01-consensus-optimistic-democracy.svg": "How a non-deterministic result reaches consensus: a leader proposes, validators re-derive and vote, disagreement triggers an appeal.",
    "02-transaction-lifecycle.svg": "Where the web + LLM work happens and where the money math happens, inside one write transaction.",
    "03-security-boundary.svg": "The single most important picture: the model only emits a label; the contract owns every decision and number.",
    "04-fee-anatomy.svg": "What a fee quote is made of, and why it is an upper bound rather than the settled cost.",
    "05-security-decision-tree.svg": "A checklist to walk every judgment in your contract down before shipping.",
}


def gallery(order):
    cards = []
    for name in order:
        svg_inline = open(os.path.join(OUT, name), encoding="utf-8").read()
        # strip the XML width/height so it scales to the card
        svg_inline = svg_inline.replace('width="940"', 'width="100%"', 1)
        cards.append(f'<figure><div class="d">{svg_inline}</div>'
                     f'<figcaption>{esc(CAPTIONS[name])}</figcaption></figure>')
    css = """
    :root{color-scheme:light dark;--fg:#1a1a1a;--bg:#fff;--muted:#666;--line:#e2e2e2;--card:#fafbfc}
    @media(prefers-color-scheme:dark){:root{--fg:#e8e8e8;--bg:#16181c;--muted:#9aa0a6;--line:#2a2d33;--card:#1b1e24}}
    body{margin:0;font:16px/1.6 -apple-system,'Segoe UI',Roboto,sans-serif;color:var(--fg);background:var(--bg)}
    header{max-width:980px;margin:0 auto;padding:3rem 1.5rem 1rem}
    h1{font-size:1.9rem;margin:0 0 .3rem}.lead{color:var(--muted);margin:0}
    main{max-width:980px;margin:0 auto;padding:1.5rem}
    figure{margin:0 0 2.5rem;border:1px solid var(--line);border-radius:12px;background:var(--card);overflow:hidden}
    .d{padding:.5rem 1rem}.d svg{display:block;height:auto}
    figcaption{padding:.9rem 1.2rem;border-top:1px solid var(--line);color:var(--muted);font-size:.95rem}
    a{color:inherit}"""
    html_doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>GenLayer concept diagrams</title><style>{css}</style></head><body>'
                f'<header><h1>GenLayer concept diagrams</h1>'
                f'<p class="lead">Theme-aware SVG visual aids for GenLayer Intelligent Contracts. '
                f'Each diagram is a standalone SVG in <code>svg/</code> that reads on light and dark backgrounds — '
                f'reuse them in docs, slides or READMEs (MIT).</p></header><main>'
                + "".join(cards) + '</main></body></html>')
    with open(os.path.join(os.path.dirname(OUT), "index.html"), "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("wrote index.html")


def main():
    os.makedirs(OUT, exist_ok=True)
    diagrams = {
        "01-consensus-optimistic-democracy.svg": d1(),
        "02-transaction-lifecycle.svg": d2(),
        "03-security-boundary.svg": d3(),
        "04-fee-anatomy.svg": d4(),
        "05-security-decision-tree.svg": d5(),
    }
    for name, content in diagrams.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(content)
        print("wrote svg/" + name, f"({len(content)} bytes)")
    gallery(list(diagrams.keys()))


if __name__ == "__main__":
    main()
