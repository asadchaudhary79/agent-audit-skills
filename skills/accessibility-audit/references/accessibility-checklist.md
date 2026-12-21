# Accessibility Checklist (WCAG 2.2 level AA, from code)

Finding prefix: `A11Y-`. Cite the WCAG success criterion in every finding (e.g. "WCAG 2.2 SC 1.1.1").
Work from source (components, pages, styles, design tokens). Automated tools find about a third of
real issues, so read the components too.

**Tools (local only, optional):** `eslint-plugin-jsx-a11y` / `eslint-plugin-vuejs-accessibility`
run on the code; `axe-core` or `pa11y` **only against a local dev server you started yourself**, never
against production or staging URLs without the user's consent. Record exact commands.

## A0. Scope

- [ ] UI stack (React/Next.js, Vue, Svelte, React Native/Expo, server templates) and component
      library (MUI, Radix, shadcn/ui, Headless UI…). Accessible primitives reduce risk; custom
      widgets increase it.
- [ ] Key pages/flows to cover: sign-up/login, main navigation, primary task flow, checkout/forms,
      modals, error states. List them; review shared components once.

## A1. Perceivable

- [ ] **1.1.1 Non-text content:** every meaningful `<img>`/`Image` has `alt`; decorative images have
      `alt=""`; icon-only controls have an accessible name; SVG icons are `aria-hidden` when decorative.
- [ ] **1.3.1 Info and relationships:** semantic landmarks (`header`, `nav`, `main`, `footer`), heading
      order (one `h1`, no skipped levels), lists as lists, tables with `th`/`scope`, form fields
      programmatically labelled (`<label for>`, `aria-labelledby`), related fields grouped (`fieldset`).
- [ ] **1.3.5 Identify input purpose:** `autocomplete` on personal-data inputs (name, email, address, cc).
- [ ] **1.4.3 / 1.4.11 Contrast:** text ≥ 4.5:1 (large text ≥ 3:1); UI components and focus indicators
      ≥ 3:1. Check design tokens/Tailwind config for low-contrast pairs (light grey on white,
      placeholder text used as label).
- [ ] **1.4.4 / 1.4.10 Resize and reflow:** no fixed pixel heights that clip text; no horizontal
      scrolling at 320 px; viewport does not disable zoom (`maximum-scale=1`, `user-scalable=no`).
- [ ] **1.4.12 Text spacing**, **1.4.13 Content on hover/focus** (tooltips dismissible, hoverable).
- [ ] Media: captions for video (1.2.2), no autoplay audio (1.4.2).

## A2. Operable

- [ ] **2.1.1 Keyboard:** every interactive element is reachable and usable by keyboard. Flag
      `onClick` on `div`/`span`/`li`/`img` without `role`, `tabIndex` and key handlers; custom
      dropdowns, sliders, tabs and menus without keyboard support.
- [ ] **2.1.2 No keyboard trap;** modals trap focus **while open** and return focus on close; `Esc` closes.
- [ ] **2.4.1 Bypass blocks:** skip link to main content.
- [ ] **2.4.2 Page titled;** **2.4.4 Link purpose** (no "click here" without context); **2.4.6 Headings
      and labels** descriptive.
- [ ] **2.4.3 Focus order** logical; no positive `tabIndex`.
- [ ] **2.4.7 Focus visible / 2.4.11 Focus not obscured (2.2):** no `outline: none`/`outline-none`
      without a visible replacement; sticky headers don't cover the focused element.
- [ ] **2.5.7 Dragging movements (2.2):** drag-only interactions have a single-pointer alternative.
- [ ] **2.5.8 Target size (2.2):** interactive targets ≥ 24×24 CSS px or enough spacing.
- [ ] **2.2.1 / 2.3.1** timing adjustable; no flashing content; respects `prefers-reduced-motion`.

## A3. Understandable

- [ ] **3.1.1 Language of page:** `<html lang>` set (and `lang` on parts in other languages).
- [ ] **3.2.x** no unexpected context change on focus/input (auto-submitting selects, auto-redirects).
- [ ] **3.3.1 / 3.3.3 Error identification and suggestion:** errors are in text, linked to the field
      (`aria-describedby`, `aria-invalid`), not only color; **3.3.2 Labels or instructions** present
      (placeholder is not a label).
- [ ] **3.3.7 Redundant entry / 3.3.8 Accessible authentication (2.2):** no re-typing of known data;
      login does not rely on a cognitive test without an alternative (allow paste and password managers).

## A4. Robust

- [ ] **4.1.2 Name, role, value:** custom widgets use correct ARIA roles/states (`aria-expanded`,
      `aria-selected`, `aria-checked`); no ARIA that contradicts native semantics; no `aria-hidden` on
      focusable elements.
- [ ] **4.1.3 Status messages:** toasts, form results, cart updates announced via `role="status"` /
      `aria-live`.

## A5. Mobile (React Native / Expo, if present)

- [ ] `accessibilityLabel`/`accessibilityRole` on touchables; `accessible` grouping; font scaling not
      disabled (`allowFontScaling={false}`); touch targets ≥ 44×44 pt.

## Severity guide

High: a core flow (sign-up, login, checkout, primary task) cannot be completed with a keyboard or
screen reader. Medium: content or controls missing names/labels, contrast failures on body text,
focus not visible. Low: best-practice and robustness issues on secondary pages.

## Output requirements

`23-accessibility.md`: scope, tools run (commands and counts), a **WCAG 2.2 AA summary table**
(`principle | criterion | status ✅/⚠️/❌/N/A | findings`), the per-flow results, a "fix first" list
(shared components first — one fix repairs many pages), and every `A11Y-` finding in the standard
template with the WCAG criterion. State clearly that this is a code review, not a conformance
certification, and that testing with real assistive technology is still needed.
