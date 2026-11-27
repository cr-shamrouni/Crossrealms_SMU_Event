# Slides: Building Trustworthy RAG Assistants for Security Teams

An animated Reveal.js + GSAP deck. Everything is vendored, so it runs offline straight from disk. There is no build step.

## Present

1. Open `index.html` in Chrome or Edge (double-click works, `file://` is fine).
2. Press `F` for fullscreen and `S` for the speaker view. The speaker notes are the full script for every slide.
3. Use the arrow keys, Space, or a clicker. Each press steps through one part of the diagram on the current slide, and going back reverses it.
4. `Esc` or `O` shows the slide overview. You can jump straight to a slide with the URL hash, for example `index.html#/21` (slides are counted from 0).

Notes:

- The speaker view opens in a pop-up window, so allow pop-ups for the file if the browser blocks them.
- If the operating system has "reduce motion" turned on, every animation jumps straight to its end state.
- The deck is designed at 1920 x 1080 and scales to any 16:9 screen.

## Before the session

The deck has 57 slides: concepts (with two context-rot slides, 9 and 10), the harness (one component at a time, in the order of the overview on slide 15; the context-rot measurement is slide 28), one lab in five parts (with the RAG triad on slide 40), a presenter-only layered guardrail section (slides 42 to 51), then tracing, the scorecard, and the close.

- **Scorecard numbers (slide 54)** come from the offline stand-in model. Replace them with the numbers from the app's Scorecard tab: edit the `SCORECARD` array in `js/animations.js`.
- **Context-rot results (slide 28)** are placeholders. Run `print_context_rot(context_rot_sweep(llm, index, ...))` from `harness/evaluation/context_rot.py` with your live model and replace the `ROTC` array in `js/animations.js`. The offline stand-in model does not degrade, so it cannot produce these numbers.
- **Context-rot research figures (slide 9)** include MRCR v2 1M results reported by third-party compilations. Check the vendor model cards before the session.
- **Part slides** name the notebook sections ("Part 1 · The agent loop" and so on) and the **YOU WRITE** cells. If you rename a part in `scripts/build_notebooks.py`, update the slide.
- **Retrieval numbers (slides 23 and 24)** were measured with `all-MiniLM-L6-v2` on the workshop corpus. Re-measure them if you change the documents or the embedding model.

## Export to PDF

1. Open `index.html?print-pdf` in Chrome (add `#/` if needed: `index.html?print-pdf#/`).
2. Print (`Ctrl+P`), destination "Save as PDF", layout Landscape, margins None, and tick "Background graphics".

Each animation step becomes its own page (about 196 pages), so the PDF shows every stage of every diagram. Wait a few seconds after the page loads before printing, so the print layout can finish.

Chrome's one-line `--print-to-pdf` flag prints before the layout is ready and gives a blank page. For a scripted export, use a headless browser library (for example Puppeteer): load `index.html?print-pdf`, wait for the `.pdf-page` elements, then call `page.pdf({ width: '1920px', height: '1080px', printBackground: true })`.

## Files

| Path | Contents |
|---|---|
| `index.html` | All slides, inline SVG diagrams, and speaker notes |
| `css/theme.css` | Brand theme: Poppins, CrossRealms colours, layout, diagram styles |
| `js/animations.js` | One GSAP timeline per animated slide, stepped by Reveal fragments |
| `assets/` | CrossRealms logos, copied unmodified from the communication kit |
| `vendor/` | Reveal.js 6.0.2 (core, notes, and highlight plugins), GSAP 3.15.1, and Poppins (400, 500, 600, 700) |

## How the animations work

A slide with `data-anim="name"` gets a paused GSAP timeline built by `B.name` in `js/animations.js`. The timeline has labels `s0`, `s1`, and so on: `s0` is the state after the slide's intro, and `sN` is the state after the Nth press. `data-steps="N"` on the slide adds N invisible Reveal fragments. Whenever a fragment is shown or hidden, the controller counts the visible fragments and tweens the timeline to the matching label, forwards or backwards. Jumping to a slide by URL or arriving from the next slide seeks straight to the right label, so the state is always consistent. In `?print-pdf` mode, each printed page seeks its own copy of the timeline to the label that matches its fragments.

Icons are from Lucide (ISC licence), inlined as SVG symbols at the top of `index.html`.
