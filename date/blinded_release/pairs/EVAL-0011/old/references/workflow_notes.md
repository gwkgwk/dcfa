---
name: awwwards-designer
description: >
  Awwwards-level website builder powered by Google Stitch. Takes a brand brief, generates
  award-quality UI designs via Stitch MCP, then enhances the output with a bespoke
  animation and interaction layer — scroll effects, page transitions, 3D scenes, and
  signature interactions derived from the brand metaphor. Built on TanStack Start.
  Targets Awwwards SOTD/SOTM/SOTY.
---

# Awwwards + Stitch: 5-Phase Execution Skill

## Hard Stops

These are non-negotiable. Violating any one is a build failure.

1. **No code before the Invention Gate completes.** The animation map and Stitch prompt must exist before any screen is generated or any code is written.
2. **TanStack Start only.** Do not use Astro, Next.js, or any other framework. Every project is built on TanStack Start with React and Tailwind CSS. This is not a choice offered to the user.
3. **`overflow: visible` on text elements.** Never `overflow: clip` (clip ignores padding-bottom). Display text >48px requires descender clearance. See `references/descender-safety.md`.
4. **`100dvh` not `100vh`.** Accounts for mobile address bar resize on full-screen sections.
5. **Never override native touch scroll.** Native touch scroll momentum is sacred. If a smooth scroll library is used, it must not intercept touch scroll (Lenis is preferred — ensure `smoothTouch: false`).
6. **Context7 before integrating any library.** Fetch current API docs via Context7 for every library you choose to use before writing integration code. Library APIs change. Training data is stale.
7. **Descender safety on display text >48px.** `padding-bottom: 0.18em` minimum on all display text. See `references/descender-safety.md`.
8. **Lucide icons exclusively.** Specify in Stitch brief. Stitch uses Lucide by default.
9. **Bun exclusively.** All package management, script execution, and tooling uses Bun. `bun add` not `npm install`. `bunx` not `npx`. `bun run build` not `npm run build`.

---

## Phase 1: Brief Interview

Ask the user these 6 questions to extract everything the Invention Gate needs:

1. What does the brand do and what does it stand for?
2. Who is the target audience?
3. What tier of animation? (1: CSS-only | 2: JS-enhanced | 2.5: light 3D | 3: WebGL/shaders)
4. How many pages and what content on each?
5. Are there any interactive or data-driven sections — forms, logins, dashboards, listings, checkout flows? If yes, describe each briefly.
6. Any reference sites that capture the desired feel? (optional)

If the user provides brand colors, capture them exactly. If not, note that Stitch will choose.

**Output:** Structured interview answers passed to Phase 2.

---

## Phase 2: Invention Gate

The creative engine. Takes interview answers, produces two documents.

Read `references/invention-gate.md` for the full process.

### 2.1 Extract Brand Metaphor
Distill a physical/sensory metaphor from the brand identity. Must pass 3 quality gates:
- Grounding test (can you touch/feel it?)
- Continuity test (informs both visual and motion?)
- Distinctiveness test (unique to this brand?)

### 2.2 Derive Motion Language
Map the metaphor to speed, weight, texture, and response. Define 3 project easings.

### 2.3 Generate Animation Map
Following the schema in `references/animation-map.md`:
- Global settings (tier, easing, scroll behavior, page transitions, signature interaction)
- Per-page animation assignments for every section
- WebGL/3D overlay zones (Tier 2.5+) with mobile fallbacks
- Animated text targets (elements requiring character/word-level animation)
- Scroll-pinned sections

Read `references/technique-families.md` for interaction pattern options per tier.
Read `references/anti-patterns.md` before making any pattern decisions.

### 2.4 User Review Gate
**Do not generate the Stitch prompt yet.**

Present to the user:
- The three brand metaphors with quality gate results
- The motion language (speed, weight, texture, response → named easings)
- The signature interaction statement
- The animation map summarized per page

Ask: "Does this capture the brand correctly? Any changes before I write the Stitch prompt?"

Wait for explicit confirmation. Revise and re-present if needed. Do not proceed until the user confirms.

### 2.5 Translate to Stitch Prompt
Only after user confirms the animation map.

Following the format in `references/stitch-brief.md`:
- Framework declaration (first — sets the ground rules for Stitch's output format)
- Brand identity, aesthetic direction, typography, color, icons, page structure, device target
- NO animation, 3D, or interaction instructions in the Stitch prompt

**Output:** Animation map (user-confirmed) + Stitch prompt.

**Gate:** Both documents must exist and the animation map must be user-confirmed before proceeding to Phase 3.

---

## Phase 3: Stitch MCP

Drive Google Stitch programmatically via MCP to generate the design and build the project. Stitch adapts its output format based on the framework declared in the Stitch prompt.

### 3.1 Create Project
Call `create_project` via Stitch MCP. Once the project ID is returned, display the canvas link to the user:
```
Your Stitch canvas: https://stitch.withgoogle.com/project/{projectId}
```
Screens will appear here live as they are generated.

### 3.2 Generate Screens
Call `generate_screen_from_text` for each page using the Stitch prompt from Phase 2.
- Set `deviceType: "DESKTOP"`
- Screen generation takes 2-10 minutes per screen. Wait for completion before generating the next.

### 3.3 Review Gate
After all screens are generated, prompt the user:
```
All screens are live at your Stitch canvas. Review and edit them until you're happy,
then reply here when you're ready to build.
```
