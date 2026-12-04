---
name: benchmarking
description: >-
  Micro-benchmark and iteratively improve hot paths in any codebase: baseline first, mandatory improvement suggestions (bottleneck + 3 creative ideas + recommended next step), bounded attempts, user lock-in checkpoints, then human WHY comments after lock-in. Use when the user asks to benchmark, profile, optimize performance, compare implementations, or measure µs/op before shipping perf changes. Applies to Bun/Node, React, Next.js, browser code, and extensions.
metadata:
  version: 1.0.0
  author: illyism
  source: https://il.ly/skills/benchmarking
---

# Micro-benchmarking

Encode **process**, not target numbers. Numbers change; the workflow stays fixed.

## Harness setup

```
Measuring a live page / tab / paint (DOM, RSC, navigation)?
├── Yes → Available browser tools + CDP is enough. Do not copy a µs harness.
│         Round 0 = nodes, images, TTFB, nav ms, heap. Report ms, not µs/op.
└── No (pure function / mapper / transform)
    ├── Harness exists in repo? → use tools/benchmark-*.mjs or scripts/bench/*
    └── No → copy from this skill's `scripts/` folder
             benchmark-harness.mjs + benchmark-run-all.mjs
             add package.json script: "benchmark": "bun tools/benchmark-run-all.mjs"
```

| Artifact | Typical location |
|---|---|
| Benchmark suites | `tools/benchmark-<domain>.mjs` or `scripts/bench/<domain>.mjs` |
| Shared harness | `benchmark-harness.mjs` (same dir as suites) |
| Domain catalog | `tools/benchmark-domains.md` (optional; use [domains-template.md](domains-template.md)) |
| Stack notes | [stacks.md](stacks.md) — React, Next.js, Node, DOM, IDB |

Benchmarks are **not** in CI. They are local decision tools before merging perf work.

---

## Step 0: Classify the work

```
Is this a perf investigation or a perf change?
├── Investigation only → run suites → Round 0 table → Suggest block → stop (unless user picks a suggestion)
└── Perf change → Improvement loop + Steps 1–6
```

```
No benchmark suite exists for this domain yet?
├── Yes → read hot path in src/ → propose suite outline in Suggest block → ask user before scaffolding
└── No → run existing suite
```

```
What surface are you measuring?
├── Pure function (no DOM, no I/O)
│   └── Import from src/ directly; use bench / benchSamples
├── React / Next client component
│   └── happy-dom or jsdom; see stacks.md
├── Server handler / RSC data path
│   └── Mock Request; bench transform only — see stacks.md
├── DOM pipeline (offline / unit)
│   └── happy-dom + HTML fixtures
├── Storage (IDB, SQLite)
│   └── polyfill in test runtime OR manual trace — never fake
└── Full page / tab / cold start / “which view is heavy?”
    └── Live browser + CDP. Valid Round 0. No harness, no Lighthouse required.
```

Live **DOM / CDP is first-class**, not a fallback. Open the real page, lock the tab, `Runtime.evaluate` + `Performance.getMetrics`. A table of nodes / images / TTFB / heap **is** the baseline. Skip copying `benchmark-harness.mjs` unless you are timing a pure function. Use the web-perf skill only when you need CWV / Lighthouse — not for “how fat is this tab?”

Stack-specific setup: [stacks.md](stacks.md).

---

## Suggest block (mandatory after every benchmark)

**Always** output this after Round 0 — investigation-only **and** improvement loop. Do not stop at a table alone. Do not jump straight to coding without surfacing suggestions unless the user already said "implement #1".

```
After benchmark numbers are in chat
├── Write Suggest block (template below)
├── State one Recommended next step (single sentence, bold the verb)
└── Then:
    ├── Investigation only → wait for user pick
    └── Improvement loop → Phase B uses the same 3 ideas; ask before Attempt 1 unless user said "try #1" / "proceed"
```

### Template

```markdown
### Bottleneck
<1–2 sentences: what dominates µs/op from numbers + a quick read of the hot path>

### Worth optimizing?
<Yes | Probably not | Need more data> — <one line tied to ship gate: ≥1.15× or ≥100µs user-visible>

### Ideas
1. **<Structural>** — <what> · <why from bottleneck> · risk: low|med|high
2. **<Cache / amortize>** — …
3. **<Less work>** — …

**Recommended next step:** <Try idea #N | Add benchmark for `<fn>` first | Lock in — already within noise | Stop — cost > payoff>
```

### Suggestion rules (strict)

| Rule | Why |
|---|---|
| Exactly **3** ideas, one per kind (structural / cache / less work) | Same breadth as Phase B |
| **Recommend one** next step — never leave a flat list | Agent proposes, not only measures |
| Tie every idea to **Round 0 numbers or code path** | Untethered ideas read generic |
| If cold path is ≥3× slower than warm, **one idea must address cold** | Warm-only wins often lie |
| If no suite exists **and** the surface is a pure function, recommend **scaffold benchmark** first | Can't optimize what you can't measure. Live page/tab → CDP table is enough; do not scaffold a harness. |
| At user checkpoint, repeat a one-line **Suggestion:** (`I'd lock in #2 because…`) | Informed nudge |

**Investigation-only still suggests.** Reporting numbers without ideas forces the user to invent the strategy.

---

## Improvement loop (perf changes only)
