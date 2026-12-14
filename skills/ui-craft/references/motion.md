# Motion and interaction

Adapted from Emil Kowalski's design-engineering skills (MIT, see `../CREDITS.md`). For gestures, drag, sheets, React Native, and deep performance work, his full set (`npx skills add emilkowalski/skills`) goes further than this file.

## Decide in this order

### 1. Should it animate at all?

| How often the user sees it | Decision |
|---|---|
| Hundreds of times a day: keyboard shortcuts, command palette open and close, arrow-key navigation | No animation |
| Tens of times a day: hover, list navigation, tab switches | Remove or make it very short (≤ 150ms) |
| Occasionally: modals, drawers, toasts, menus | Standard animation |
| Rarely: onboarding, first success, empty-to-filled | Room for more character |

Keyboard shortcuts and arrow-key navigation get no animation: they are repeated so often that any motion reads as lag. A dialog opened with Enter animates the same as one opened by a click.

### 2. What is it for?

Valid reasons: keeping space consistent (a toast leaves the way it came), showing a state change, explaining how something works, confirming a press, softening a change that would otherwise jump. "It looks cool" is not a reason for something seen every day.

### 3. Which easing?

- Entering or exiting → **ease-out** (fast start, the response is immediate).
- Moving or morphing on screen → **ease-in-out**.
- Hover and colour changes → `ease`.
- Constant motion (progress, marquee) → `linear`.
- **Never `ease-in` for UI.** It starts slowly, at the exact moment the user is watching; a 200ms `ease-in` dropdown feels slower than a 200ms `ease-out` one.

The built-in curves are weak. Define strong ones once:

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
  --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1); /* iOS-like sheet */
}
```

### 4. How long?

| Element | Duration |
|---|---|
| Press feedback | 100–160ms |
| Tooltip, small popover | 125–200ms |
| Dropdown, select, menu | 150–250ms |
| Modal, drawer, sheet | 200–500ms |
| Toast | about 400ms |
| Page or view transition | 200–300ms |

UI animation takes 300ms at most; modals, drawers, sheets and toasts may take up to 500ms. Exits run a little faster than entrances (enter 250ms, exit 200ms): the user has already decided.

## Component rules

- **Press feedback.** Every pressable element scales slightly on press:
  ```css
  .button { transition: transform 160ms var(--ease-out); }
  .button:active { transform: scale(0.97); }
  ```
  Keep the scale between 0.95 and 0.98.
- **Never enter from `scale(0)`.** Start from `scale(0.95)` with `opacity: 0`; nothing in the real world appears from nothing.
- **Popovers grow from their trigger.** Set `transform-origin` to the trigger side (Radix and Base UI expose `var(--radix-popover-content-transform-origin)` / `var(--transform-origin)`). Modals are the exception: they belong to the viewport and grow from the centre.
- **Tooltips:** a delay before the first one (about 300–500ms), then instant with no animation while the pointer moves to neighbours.
- **Transitions over keyframes** for anything that can be re-triggered quickly (toasts, toggles, menus): a transition retargets from where it is, a keyframe animation restarts from zero.
- **Enter without JavaScript** using `@starting-style`:
  ```css
  .menu {
    transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out);
    @starting-style { opacity: 0; transform: translateY(-4px) scale(0.98); }
  }
  ```
  `@starting-style` covers the entrance. To animate the exit of an element that becomes `display: none`, add `display 180ms allow-discrete` to the transition (and `overlay … allow-discrete` for popovers and dialogs in the top layer).
- **Stagger** a group entrance by 30–80ms per item, with slightly uneven gaps, and never block interaction while it plays.
- **Springs** for things the user drags or can interrupt mid-motion; keep `bounce` at 0.1–0.3 and use none in dense data UI. Motion: `{ type: "spring", duration: 0.5, bounce: 0.2 }`.

## Page and view transitions (交互转场)

AI-built apps usually swap screens with no transition at all, or with a long slide, and that is what makes navigation feel "plastic" even when each screen looks good.

- **Continuity:** when one element exists on both screens (a card that opens into its detail page, a thumbnail that becomes the hero image), let it travel: a shared element transition. With the View Transitions API, give both the same `view-transition-name` and start the change with `document.startViewTransition()` (same-document) or `@view-transition { navigation: auto; }` (cross-document: both pages carry the rule and share one origin). Framework routers (Next.js, React Router, Astro) have their own hooks for it.
- **Direction:** forward navigation moves content in from the right or from below, back reverses it. Keep the offset small (8–24px) and pair it with a fade; full-screen slides feel slow on desktop.
- **Crossfade** for unrelated screens: 200–250ms opacity, optionally `filter: blur(2px)` on the outgoing state, which blends the two states so the eye reads one change instead of two overlapping pictures.
- **Keep the chrome still.** Navigation bars, sidebars and tabs that exist on both screens don't animate; only the content area changes.
- **Loading:** show the new screen's skeleton immediately instead of holding the old screen while data loads.

## Performance and accessibility

- Animate only `transform` and `opacity`; `width`, `height`, `top`, `margin` and `padding` force layout every frame. Animate `blur()` only below about 20px.
- List the properties: `transition: transform 200ms, opacity 200ms`, never `transition: all` (Tailwind: `transition-transform`, `transition-opacity`, `transition-colors`, not `transition-all`).
- Gate hover motion behind `@media (hover: hover) and (pointer: fine)`: on touch screens a tap fires hover and leaves it stuck. Tailwind v4's `hover:` already applies `(hover: hover)`.
- `prefers-reduced-motion: reduce` means fewer and gentler animations, not none: keep opacity and colour fades, drop movement and scale.
  ```css
  /* after the base .menu rules, so it wins */
  @media (prefers-reduced-motion: reduce) {
    .menu { transition: opacity 150ms ease; }
  }
  ```
  With `transform` gone from the transition the menu fades without moving.
  In Motion, read `useReducedMotion()` and set the movement offsets to 0. Tailwind has `motion-reduce:` and `motion-safe:` variants.

## Words that get the right animation from an AI

Use the exact term instead of "make it smoother": `ease-out 200ms`, `spring with bounce 0.2`, `shared element transition`, `crossfade with 2px blur`, `stagger 50ms`, `scale from 0.95 with fade`, `transform-origin at the trigger`, `rubber-band at the edge`, `interruptible`. More mappings from everyday words are in `vocabulary.md`.
