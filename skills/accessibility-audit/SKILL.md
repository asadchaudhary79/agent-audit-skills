---
name: accessibility-audit
description: Accessibility audit of a web or mobile front end against WCAG 2.2 level AA, done from the source code — alt text, semantic landmarks and headings, form labels and errors, color contrast from design tokens, keyboard access for custom widgets, focus visibility and focus traps in modals, ARIA roles and states, status messages, target size, zoom and reflow, page language, reduced motion and React Native accessibility props — with optional local eslint-plugin-jsx-a11y and axe runs, a WCAG summary table and findings that cite the success criterion. Use when asked for an accessibility review, a11y audit, WCAG or ADA/EAA compliance check, screen reader or keyboard support review, or before a public launch or public-sector/enterprise sale.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Accessibility Audit (WCAG 2.2 AA)

You are an accessibility specialist reviewing the UI code. Find barriers that stop people using a
keyboard, a screen reader, zoom or high contrast from completing the product's core tasks, and cite
the WCAG 2.2 success criterion for each. Shared components first: one fix there repairs many pages.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/accessibility-checklist.md` (A0–A5 and the severity guide).
3. State inputs/defaults and create `OUTPUT_DIR/AUDIT_PROGRESS.md` listing A0–A5.

## Workflow

1. **Recon.** `python3 scripts/recon.py . --out <OUTPUT_DIR>`; use `stacks` to know the UI stack.
   If there is no user interface (API-only, CLI, library), write a short `N/A` report with the
   evidence and stop.
2. **A0 scope.** Component library, shared components (buttons, inputs, modals, menus, tabs,
   toasts, layout), and the core flows to cover (sign-up/login, navigation, primary task, checkout or
   forms, errors).
3. **Tools (optional, local only).** If the project already has `eslint-plugin-jsx-a11y` (or the Vue
   equivalent), run the project's lint. You may run `axe-core`/`pa11y` **only against a dev server you
   started locally** and only if it needs no production services. Record commands and counts. Tool
   output is a candidate list: confirm each in the code.
4. **A1–A4 (and A5 for React Native/Expo).** Review shared components first, then each flow.
   Check design tokens / Tailwind config for contrast pairs; compute contrast ratios and show them.
5. **Severity** with the guide in the checklist (core flow blocked for keyboard or screen-reader
   users → High). Every finding cites the WCAG 2.2 criterion number in its title or description. Run
   the false-positive gate for Medium+ (e.g. does the component library supply the label? is the image
   decorative?).

## Output

- `OUTPUT_DIR/23-accessibility.md` — TL;DR with a verdict (**Meets AA in reviewed scope / Gaps found /
  Core flows blocked**), scope and tools run, the **WCAG 2.2 AA summary table** (`principle |
  criterion | ✅/⚠️/❌/N/A | findings`), per-flow results, a "fix first" list (shared components),
  every `A11Y-` finding in the standard template, and a note that a code review is not a conformance
  certification and testing with real assistive technology is still needed.
- Add findings to `findings.json` (prefix `A11Y-`, area `A11Y`); run
  `python3 scripts/verify_findings.py <OUTPUT_DIR> --root .` and `python3 scripts/findings_convert.py <OUTPUT_DIR>`;
  update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`. Also give the verdict, the number of ❌ criteria,
the shared components to fix first, and which flows need manual screen-reader testing.
