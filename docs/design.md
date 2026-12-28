# Namao design system

Values come from `tokens.json`; `web/app/tokens.css` holds the same values. Bar: WCAG 2.2 AA (NFR-ACC-001).

**Idea.** A dark, quiet room with one light on: the tool. The glowing wave runs behind it and nothing else on the page glows as much. Source: the owner's two reference pictures (see `ux-foundations.md`).

**Colour.** Near-black navy ground. Lime is the only accent and means "do this" or "this is chosen". Aqua appears in the wave and the progress bar, gold only for "coming soon". Never use lime for long text.

**Type.** Onest, one family. Headings 600 with tight spacing; body 400 at 17 px. Sentence case everywhere.

**Shape.** Controls 10 px, cards 14 px, large panels 22 px, small choices fully round.

| Part | States |
|---|---|
| Button | normal, hover (brighter, soft glow), focus ring, disabled (grey-green) |
| Link field | empty, filled, focus; Paste shows only where the browser allows it |
| Result | waiting with place in line, found, choosing, preparing with percent, ready, problem |
| Quality chip | off, on (lime), focus ring |
| Store row | coming soon, live, your browser (lime border) |

**Layout.** 72 rem wide at most, one column under 960 px, tested from 360 px. Controls at least 44 px tall.

**Motion.** Only the wave moves by itself, at 30 frames a second, and stops when off screen. With "reduce motion" everything is still.

**Words.** Plain and short. Say what went wrong and what to do next. No invented users, ratings or partner logos. Do not promise private videos, watermark removal or YouTube.

**Rules for code.** No inline `style` attributes and no scripts from elsewhere: the page policy blocks both, and the build stops if it finds the first.
