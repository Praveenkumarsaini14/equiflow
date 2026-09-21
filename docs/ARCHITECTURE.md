# EquiFlow — System Architecture & Design

## Table of Contents
1. [Core Concept](#1-core-concept)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Component Tree](#3-component-tree)
4. [Data Architecture](#4-data-architecture)
5. [State Management](#5-state-management)
6. [Chart Engine Architecture](#6-chart-engine-architecture)
7. [XAI Engine Design](#7-xai-engine-design)
8. [Deployment Architecture](#8-deployment-architecture)

---

## 1. Core Concept

EquiFlow is a **Client-Side Intelligence Platform** — meaning all computation, AI logic, restructuring calculations, and chart rendering happen entirely in the user's browser. There is no backend server required for the prototype.

```
                    ┌─────────────────────────────────────┐
                    │         MFI Field Officer            │
                    │      / Underwriter (Browser)         │
                    └──────────────┬──────────────────────┘
                                   │  HTTP (file:// or HTTPS)
                                   ▼
                    ┌─────────────────────────────────────┐
                    │          index.html (SPA)           │
                    │                                     │
                    │  ┌─────────┐   ┌─────────────────┐ │
                    │  │  React  │   │  Babel Standalone│ │
                    │  │   18    │◄──│  (JSX Runtime)  │ │
                    │  └────┬────┘   └─────────────────┘ │
                    │       │                             │
                    │  ┌────▼──────────────────────────┐ │
                    │  │        App State (useState)   │ │
                    │  │  • selectedBorrower            │ │
                    │  │  • flexTolerance (0/1/2)      │ │
                    │  │  • scheduleGenerated (bool)   │ │
                    │  │  • weatherShockActive (bool)  │ │
                    │  │  • activeTab (chart/table)    │ │
                    │  └────┬──────────────────────────┘ │
                    │       │                             │
                    │  ┌────▼──────────────────────────┐ │
                    │  │     SVG Chart Engine           │ │
                    │  │  • AreaChart (Cash-Flow)       │ │
                    │  │  • BarChart (Schedule Comp.)  │ │
                    │  └───────────────────────────────┘ │
                    └─────────────────────────────────────┘
```

---

## 2. High-Level Architecture

### Architecture Pattern: **Feature-Sliced Single Component App**

Since this is a hackathon prototype delivered as a single HTML file, the architecture follows a **vertical slice pattern** — each major feature area (Cash Flow, Restructuring, XAI) is self-contained within its React component.

```
┌──────────────────────────────────────────────────────────────────┐
│                        index.html                                │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  CDN DEPENDENCIES (loaded in <head>)                       │  │
│  │  react@18 │ react-dom@18 │ babel-standalone@7.23          │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  STATIC DATA LAYER (JS Objects)                            │  │
│  │  BORROWERS { A, B, C } — cash flow, schedule, XAI         │  │
│  │  MONTHS ['Jan'..'Dec']                                     │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  COMPONENT LAYER (React 18)                                │  │
│  │                                                            │  │
│  │  App (root)                                                │  │
│  │  ├── Toast (notification overlay)                         │  │
│  │  ├── Header                                               │  │
│  │  │   ├── Logo                                             │  │
│  │  │   ├── MacroStats (4 portfolio KPIs)                   │  │
│  │  │   └── BorrowerSelector (dropdown)                     │  │
│  │  ├── Main                                                 │  │
│  │  │   ├── MetricStrip (4 borrower KPI cards)             │  │
│  │  │   └── SplitWorkspace                                  │  │
│  │  │       ├── LeftPanel                                   │  │
│  │  │       │   ├── BorrowerInfoCard                        │  │
│  │  │       │   ├── AreaChart (SVG)                         │  │
│  │  │       │   └── MonthlyBreakdownTable                   │  │
│  │  │       └── RightPanel                                  │  │
│  │  │           ├── RestructuringEngine                     │  │
│  │  │           │   ├── FlexToleranceSlider                 │  │
│  │  │           │   └── GenerateButton                      │  │
│  │  │           ├── ScheduleComparison                      │  │
│  │  │           │   ├── SummaryChips (3 KPIs)              │  │
│  │  │           │   ├── BarChart (SVG) [tab: chart]         │  │
│  │  │           │   └── ComparisonTable [tab: table]        │  │
│  │  │           ├── XAIEvidencePanel (4 cards)             │  │
│  │  │           └── ActionButtonsPanel                      │  │
│  │  └── Footer                                              │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. Component Tree

### Detailed Component Breakdown

```
App
│   State: bid, flex, generated, loading, shock, toast, tab, key
│   Computes: dynEMI[], totalOrig, totalDyn, score/stress colors
│
├── Toast
│   Props: msg, type (success|danger|info|warning), onClose
│   Auto-dismiss: 4.8 seconds
│
├── <header>
│   ├── Logo (static SVG + gradient text)
│   ├── Stats Strip (4× hardcoded portfolio KPI badges)
│   └── <select> BorrowerSelector
│           onChange → setBid, setGen(false), setShock(false), setKey++
│
├── <main>
│   ├── Metrics Strip (4× metric cards)
│   │       Data: loan, emi, defaultCount, officer — from DATA[bid]
│   │
│   └── Split Grid (CSS Grid 1fr 1fr → 1fr on mobile)
│       │
│       ├── LEFT PANEL
│       │   ├── BorrowerInfoCard
│       │   │       Data: name, type, sub, score, stressTag, stressColor
│       │   │
│       │   ├── AreaChart (key={key} forces re-mount on change)
│       │   │       Props: data=cf[], emi, stressIdx[], shockIdx[], shock
│       │   │       Internal state: tip (hover tooltip position + idx)
│       │   │       SVG: 500×180 viewBox, responsive via 100% width
│       │   │       Renders: gradient fills, area paths, stress ReferenceAreas,
│       │   │                dots, axis labels, hover crosshair
│       │   │
│       │   └── MonthlyBreakdownTable
│       │           Maps: cf[] × 12 months
│       │           Computes: actualCa (with shock applied), diff, stress flag
│       │
│       └── RIGHT PANEL
│           ├── RestructuringEngineCard
│           │       Slider: flex 0→2, onChange → setFlex, setGen(false)
│           │       Button: onClick → setLoading(true), setTimeout 1.9s → setGen(true)
│           │
│           ├── ScheduleComparisonCard
│           │       Tabs: chart | table (setTab)
│           │       Summary chips: totalOrig, totalDyn, stressIdx.length
│           │       BarChart (key={`bc-${key}`})
│           │           Props: orig[], dyn[], generated, types[]
│           │           Colors: normal=cyan, reduced=amber, interest=red, surge=green
│           │       ComparisonTable: maps MONTHS × schData
│           │
│           ├── XAIEvidencePanel
│           │       Maps: DATA[bid].xai[] → 4 cards
│           │       Each card: icon, title (Evidence N: title), body text
│           │
│           └── ActionButtonsPanel
│                   Approve: disabled={!generated}, onClick→notify()
│                   Export:  always enabled, onClick→notify()
│                   Shock:   always enabled, onClick→setShock(true), notify()
│
└── <footer> (static — version, model name, live dot, sync time)
```

---

## 4. Data Architecture

### Borrower Data Object Schema

```javascript
DATA = {
  'A': {
    // Identity
    name: string,           // "Ramesh Patel"
    type: string,           // "Seasonal Cotton Farmer"
    sub:  string,           // subtitle / description
    location: string,
    score: number,          // credit score 300–850

    // Loan details
    loan: number,           // principal ₹
    emi:  number,           // base monthly EMI ₹
    tenure: number,         // months
    disbursed: string,      // "Jan 2026"
    officer: string,        // field officer name

    // Risk classification
    risk: 'SEASONAL'|'ERRATIC'|'SHOCK',
    stressTag: string,      // human-readable risk summary
    stressColor: { bg, border, text },  // CSS color values

    // Cash flow (12-month projected income after expenses)
    cf: number[12],         // e.g. [12000, 9500, ...]

    // Repayment schedules (12-month)
    orig: number[12],       // standard rigid plan (all equal = emi)
    dyn:  number[12],       // EquiFlow dynamic plan (varies by month)
    types: ('normal'|'reduced'|'interest'|'surge')[12], // month classification

    // Stress indices
    stressIdx: number[],    // array of 0-based month indices under stress
    shockIdx:  number[],    // months affected by weather shock
    defaultCount: number,   // how many months would default under rigid plan

    // XAI evidence
    xai: [
      { icon: string, t: string, b: string },  // icon, title, body
      ...  // 4 items
    ]
  }
}
```

### Dynamic EMI Computation Logic

```javascript
// Called whenever flex slider changes
const computeDyn = () => b.dyn.map((v, i) => {
  let out = v;
  
  // Surge months: scale by flex multiplier
  if (b.types[i] === 'surge')
    out = Math.round(v * fmult);     // fmult: 0.75|1|1.25
  
  // Interest-only months: inverse flex (lower flex = higher floor)
  if (b.types[i] === 'interest')
    out = Math.round(v * (flex===0 ? 1.4 : flex===2 ? 0.6 : 1));
  
  return Math.max(500, out);  // ₹500 absolute minimum (covers interest)
});
```

### Weather Shock Application

```javascript
// Applied at chart render time — no mutation of source data
const actualCa = shock && b.shockIdx.includes(i)
  ? Math.round(ca * 0.35)   // 65% reduction
  : ca;
```

---

## 5. State Management

EquiFlow uses **React local state (useState)** — no Redux, no Context needed at prototype scale.

| State Variable | Type | Initial | Purpose |
|---|---|---|---|
| `bid` | `'A'|'B'|'C'` | `'A'` | Selected borrower ID |
| `flex` | `0|1|2` | `1` | Flex tolerance (Low/Balanced/Aggressive) |
| `generated` | `boolean` | `false` | Whether AI schedule has been generated |
| `loading` | `boolean` | `false` | Generate button loading state |
| `shock` | `boolean` | `false` | Weather shock simulation active |
| `toast` | `{msg,type}|null` | `null` | Active notification |
| `tab` | `'chart'|'table'` | `'chart'` | Active comparison tab |
| `key` | `number` | `0` | Incremented to force SVG chart re-mount |

### State Transition Diagram

```
[Initial: bid=A, flex=1, generated=false]
          │
          ├─ Change borrower ─────► bid=X, generated=false, shock=false, key++
          │
          ├─ Move slider ──────────► flex=N, generated=false
          │
          ├─ Click Generate ──────► loading=true
          │       (1.9s delay)
          │       └─────────────► loading=false, generated=true, key++
          │
          ├─ Click Shock ─────────► shock=true, key++
          │
          ├─ Click Approve ───────► (only if generated=true) → toast
          │
          └─ Click Export ────────► toast (always)
```

---

## 6. Chart Engine Architecture

### SVG Area Chart (Cash-Flow Timeline)

```
viewBox: 500 × 180
Padding: L=52, R=12, T=10, B=28
Inner area: 436 × 142

Coordinate System:
  scaleX(i) = padL + (i / 11) × innerW    // linear, 12 points
  scaleY(v) = padT + innerH - ((v / maxV) × innerH)  // inverted Y

Layers (bottom to top):
  1. Grid lines (horizontal, 5 ticks)
  2. Y-axis labels (₹ formatted)
  3. Stress zone ReferenceAreas (red tinted rect per stress month)
  4. EMI area fill (red gradient below the EMI line)
  5. EMI dashed line (stroke-dasharray="6,4")
  6. Cash availability area fill (green gradient)
  7. Cash availability line (stroke-width=2.5)
  8. Data point dots (r=3.5)
  9. X-axis labels (month abbreviations)
  10. Hover crosshair (vertical line at nearest data point)

Interaction:
  onMouseMove → calculate nearest index → setTip({idx, x, y})
  onMouseLeave → setTip(null)
  Tooltip: absolute div positioned at tip.{x,y}
```

### SVG Bar Chart (Schedule Comparison)

```
viewBox: 500 × 190
Each bar group width: innerW / 12 months

Per month group:
  ├── Original bar  (red, opacity 0.65)
  └── Dynamic bar   (color by type, full opacity if generated)
      Colors: normal=cyan, reduced=amber, interest=red, surge=green

Interaction: Same mouse tracking pattern as AreaChart
```

---

## 7. XAI Engine Design

The XAI (Explainable AI) engine in this prototype uses **rule-based evidence matching** — a transparent, auditable approach appropriate for regulated financial environments (RBI compliance).

```
Evidence Generation Logic:
━━━━━━━━━━━━━━━━━━━━━━━━━

Rule 1: Seasonal Pattern Detection
  IF risk === 'SEASONAL'
  THEN evidence: harvest cycle multiplier, historical default record

Rule 2: Income Variance Analysis  
  IF risk === 'ERRATIC'
  THEN evidence: festival demand spikes, revenue trend, variance threshold

Rule 3: Shock Classification
  IF risk === 'SHOCK'
  THEN evidence: shock isolation, pre-shock stability, recovery timeline

Rule 4: EMI Reduction Justification
  Always present: working capital preservation calculation,
                  stress zone quantification, model confidence %
```

### Production XAI Extension (Post-Hackathon)

In a production system, the XAI engine would be a **ML model with SHAP values**:

```
Input Features:
  • 24-month historical income data
  • Local crop/market calendar data (via government APIs)
  • Weather forecast data (IMD API)
  • Borrower repayment history
  • Peer group comparison (similar borrowers in same geography)

Output:
  • Per-month cash availability prediction (with confidence intervals)
  • SHAP feature importance → displayed as XAI evidence bullets
  • Restructuring recommendation with confidence score
```

---

## 8. Deployment Architecture

### Current (Hackathon): Static File

```
Browser ──► file:///path/to/src/index.html
         or
Browser ──► https://Equiflow.github.io/equiflow-prototype/src/
```

### Production (Post-Hackathon): Microservices

```
┌─────────────────────────────────────────────────────────────┐
│                    Production Architecture                   │
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────┐  │
│  │  React   │    │  FastAPI │    │   ML Pipeline         │  │
│  │  Next.js │◄──►│  Backend │◄──►│  • CashFlow Model    │  │
│  │  (Vercel)│    │  (AWS)   │    │  • XAI (SHAP)        │  │
│  └──────────┘    └────┬─────┘    │  • Schedule Optim.   │  │
│                       │          └──────────────────────┘  │
│                  ┌────▼─────┐                              │
│                  │PostgreSQL│◄── Borrower profiles,        │
│                  │+ Redis   │    transactions, ML features  │
│                  └──────────┘                              │
└─────────────────────────────────────────────────────────────┘
```
