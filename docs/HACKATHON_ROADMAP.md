# EquiFlow — 24-Hour Hackathon Build Roadmap

## 🏁 Overview

| Item | Detail |
|---|---|
| **Hackathon** | Fintech / MFI Innovation Hackathon |
| **Theme** | AI-Powered Financial Inclusion & Microfinance |
| **Team Size** | 2–4 members |
| **Duration** | 24 hours |
| **Deliverable** | Working interactive prototype + pitch deck + documentation |
| **Our Solution** | EquiFlow: Dynamic Microloan Repayment & Cash-Flow Planning System |

---

## ⏱️ Hour-by-Hour Sprint Plan

### 🟦 Phase 1: Foundation & Research (Hours 1–4)

---

#### ⏰ Hour 1 — Team Alignment & Problem Framing (0:00–1:00)

**Owner:** Entire team | **Location:** War room / Discord

**Tasks:**
- [ ] Read the hackathon problem statement together
- [ ] Confirm team roles:
  - Frontend Developer (React/CSS)
  - Data / Logic Developer (algorithms)
  - Designer (wireframe, color system)
  - Pitch Writer / Documenter
- [ ] Finalize the problem: *"Rigid EMI schedules cause preventable defaults for seasonal borrowers"*
- [ ] Define success criteria:
  > "A field officer can select any borrower, generate a restructured schedule, and approve it in under 3 clicks"
- [ ] Set up communication channels, shared Google Doc for notes

**Output:** Team charter, problem statement locked.

---

#### ⏰ Hour 2 — Research & Data Architecture (1:00–2:00)

**Owner:** Data Developer + Pitch Writer

**Tasks:**
- [ ] Research MFI borrower archetypes in India (read NABARD, Sa-Dhan reports)
- [ ] Identify 3 distinct borrower types:
  1. Seasonal agricultural (cotton/wheat farmer — kharif/rabi cycles)
  2. Erratic informal income (handicraft artisan — festival-linked sales)
  3. Shock-event urban worker (auto driver — vehicle repair disruption)
- [ ] Define mock data schema (12-month cash flow, base EMI, XAI reasons)
- [ ] Research RBI NPA classification thresholds (90-day rule)
- [ ] Draft key insight: *"65% of farmer defaults occur in 3 specific months — sowing season"*

**Output:** [DATA schema defined](../src/index.html), 3 borrower archetypes documented.

---

#### ⏰ Hour 3 — Design System & Wireframe (2:00–3:00)

**Owner:** Designer | **Tool:** Figma / paper sketch

**Tasks:**
- [ ] Choose design direction: **dark fintech dashboard** (slate-950 base)
- [ ] Define color tokens:
  - Primary: `#10b981` (emerald) — success, healthy
  - Secondary: `#22d3ee` (cyan) — data, info
  - Warning: `#f59e0b` (amber) — stress, reduced payments
  - Danger: `#ef4444` (red) — defaults, interest-only months
  - Background: `#070d1a` (slate-950 custom)
- [ ] Wireframe key sections:
  1. Sticky header (logo + KPIs + borrower selector)
  2. Metric strip (4 cards)
  3. Left panel (info card + area chart + table)
  4. Right panel (engine + comparison chart + XAI + actions)
- [ ] Choose font: **Inter** (Google Fonts) — premium fintech feel

**Output:** Design system locked, wireframe approved by team.

---

#### ⏰ Hour 4 — Project Setup & Scaffold (3:00–4:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Create repository structure:
  ```
  equiflow-prototype/
  ├── src/index.html
  ├── docs/
  ├── assets/
  └── README.md
  ```
- [ ] Initialize Git repository: `git init`
- [ ] Set up `index.html` scaffold:
  - Add CDN links: React 18, Babel Standalone
  - Add Tailwind CDN (optional) OR write CSS reset
  - Add Google Fonts Inter link
  - Create `<div id="root">` and `<script type="text/babel">`
- [ ] Write DATA object with Borrower A complete data
- [ ] Verify scaffold renders "Hello EquiFlow" in browser

**Output:** Working base scaffold committed to Git.

---

### 🟩 Phase 2: Core Build (Hours 5–14)

---

#### ⏰ Hours 5–6 — Header + Metric Cards (4:00–6:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build sticky header with:
  - EquiFlow logo (SVG icon + gradient text)
  - 4 macro stat badges (Portfolio Active, Healthy, Restructured, Critical)
  - Borrower selector `<select>` with 3 options
- [ ] Build metric strip (4 cards):
  - Loan Amount, Base EMI, Potential Defaults, Field Officer
  - Card colors tied to borrower's risk level
  - Hover lift animation
- [ ] Wire `useState('A')` for borrower selection
- [ ] Test: switching borrower updates all metric values

**Checkpoint:** Header + metrics render correctly for all 3 borrowers.

---

#### ⏰ Hours 7–8 — Borrower Info Card + Stress Tag (6:00–8:00)

**Owner:** Frontend Developer + Data Developer

**Tasks:**
- [ ] Build BorrowerInfoCard:
  - Avatar circle (letter + gradient)
  - Name, type, subtitle, location
  - Credit score badge (color-coded: green/amber/red)
- [ ] Build StressTag component:
  - Color-coded by stressColor (amber/orange/cyan)
  - Dynamic text from `DATA[bid].stressTag`
- [ ] Add all remaining borrower data (B and C) to DATA object
- [ ] Test: all borrower cards render with correct data

**Checkpoint:** Left panel info card complete, reactive to borrower switch.

---

#### ⏰ Hours 9–11 — SVG Area Chart (8:00–11:00)

**Owner:** Data Developer + Frontend Developer | **Critical path item**

**Tasks:**
- [ ] Implement SVG coordinate system (scaleX, scaleY functions)
- [ ] Render Y-axis grid lines and tick labels (₹ formatted)
- [ ] Render X-axis month labels
- [ ] Implement `cfArea` path (gradient fill under cash flow line)
- [ ] Implement EMI dashed horizontal line
- [ ] Add stress zone red rectangle overlays (per stressIdx)
- [ ] Render data point dots on cash line
- [ ] Implement mouse tracking:
  - `useRef` for SVG element
  - `onMouseMove` → coordinate transform → nearest index → `setTip`
  - Tooltip div positioned absolutely
- [ ] Apply weather shock: `cfVals = data.map(v => shock ? v*0.35 : v)`
- [ ] Add `key={key}` prop for forced re-mount on data change

**Checkpoint:** Interactive area chart with tooltips, stress zones, shock simulation.

---

#### ⏰ Hour 12 — Monthly Breakdown Table (11:00–12:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build 4-column table: Month | Cash Available | EMI Due | Surplus/Deficit
- [ ] Color logic:
  - Row background: red-tinted for deficit months
  - Month text: red for deficit, slate for normal
  - Delta: `▼` red for deficit, `▲` green for surplus
- [ ] Apply shock to `actualCa` values in table
- [ ] Add alternating row background (`.row-alt:nth-child(even)`)

**Checkpoint:** Table renders all 12 months, updates with shock.

---

#### ⏰ Hour 13 — Restructuring Engine UI (12:00–13:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build Restructuring Engine card (right panel top)
- [ ] Custom CSS range slider:
  - Gradient track (emerald → cyan)
  - Glowing custom thumb
  - 3 positions: 0=Low, 1=Balanced, 2=Aggressive
- [ ] Slider label updates dynamically with color (cyan/green/amber)
- [ ] "Generate AI Restructured Schedule" button:
  - Gradient background (emerald → cyan)
  - Hover lift + glow effect
  - Loading state: spinning SVG icon + "Analysing Cash Patterns…"
  - `disabled` when loading
- [ ] Wire `handleGen`: `setLoading(true)` → 1.9s → `setGen(true)`, `setKey++`
- [ ] Wire slider `onChange`: `setFlex`, `setGen(false)`

**Checkpoint:** Engine card interactive, loading animation works.

---

#### ⏰ Hour 14 — SVG Bar Chart (13:00–14:00)

**Owner:** Data Developer + Frontend Developer

**Tasks:**
- [ ] Implement BarChart SVG (similar coordinate system to AreaChart)
- [ ] Render two bars per month: original (red) + dynamic (color by type)
- [ ] Bar colors when `generated=true`: normal=cyan, reduced=amber, interest=red, surge=green
- [ ] Bar colors when `generated=false`: grey (not yet generated)
- [ ] Mouse hover tooltip (same pattern as AreaChart)
- [ ] Built-in SVG legend (Standard Plan / EquiFlow Dynamic)
- [ ] Wire `key={`bc-${key}`}` for re-mount

**Checkpoint:** Bar chart renders, turns colorful when schedule generated.

---

### 🟨 Phase 3: Features & Polish (Hours 15–20)

---

#### ⏰ Hour 15 — Schedule Comparison Summary + Table Tab (14:00–15:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build 3 summary chips: Standard Total | EquiFlow Total | Defaults Averted
- [ ] Build tab toggle (chart / table) with active state styling
- [ ] Build comparison table (5 columns: Month | Standard | EquiFlow | Type | Δ)
- [ ] Type badge: color-coded pill per payment type
- [ ] Delta column: green for reduction, amber for increase

**Checkpoint:** Both tabs work, all values update when borrower/flex changes.

---

#### ⏰ Hours 16–17 — XAI Evidence Panel + Action Buttons (15:00–17:00)

**Owner:** Data Developer + Frontend Developer

**Tasks:**
- [ ] Build XAI Evidence panel:
  - Header with purple icon, signal count badge
  - 4 evidence cards, each with: emoji icon, "Evidence N: Title", body text
  - Hover border highlight (emerald)
- [ ] Write XAI text for all 3 borrowers (4 signals each)
- [ ] Build Action Buttons panel:
  - Approve: disabled when `!generated`, gradient primary button
  - Export PDF: always enabled, secondary style
  - Simulate Weather Shock: danger gradient (red → purple)
- [ ] Wire all button handlers with `notify()` calls
- [ ] Show "Generate first" hint text when not generated

**Checkpoint:** All actions work, approval locked until schedule generated.

---

#### ⏰ Hour 18 — Toast Notification System (17:00–18:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build Toast component:
  - Fixed position top-right
  - 4 types: success (green), danger (red), info (cyan), warning (amber)
  - Icon per type: ✅ 🚨 ℹ️ ⚠️
  - Auto-dismiss after 4.8s via `useEffect + setTimeout`
  - Manual dismiss with ✕ button
  - Slide-up entry animation
- [ ] Wire `notify(msg, type)` helper across all interactions
- [ ] Test all notification triggers:
  - Borrower switch → info
  - Schedule generated → success
  - Approve → success
  - Export → info
  - Weather Shock → danger

**Checkpoint:** All toasts appear, auto-dismiss, manual close works.

---

#### ⏰ Hour 19 — Portfolio Risk Bar + Footer (18:00–19:00)

**Owner:** Frontend Developer

**Tasks:**
- [ ] Build portfolio risk distribution bar:
  - Horizontal bar: 74% green | 21% amber | 5% red
  - Legend items with loan counts
- [ ] Build footer:
  - Version, model name, RBI Compliant badge
  - Pulsing green "Live" dot
  - Live sync time (updated on load)
- [ ] Add `pulse-dot` CSS animation

**Checkpoint:** Dashboard looks complete top-to-bottom.

---

#### ⏰ Hour 20 — Responsive Design + Cross-browser (19:00–20:00)

**Owner:** Frontend Developer + Designer

**Tasks:**
- [ ] Test on Chrome, Firefox, Edge
- [ ] Test on mobile viewport (375px wide)
- [ ] Fix split grid: `@media(max-width:1100px) { .split { grid-template-columns: 1fr } }`
- [ ] Fix metrics grid: `@media(max-width:800px) { .metrics { grid-template-columns: repeat(2,1fr) } }`
- [ ] Fix header wrapping on small screens
- [ ] Test slider on touch devices
- [ ] Ensure no horizontal scroll on any viewport

**Checkpoint:** Fully responsive, works on mobile and desktop.

---

### 🟥 Phase 4: Documentation & Pitch (Hours 21–24)

---

#### ⏰ Hour 21 — Documentation (20:00–21:00)

**Owner:** Pitch Writer + Data Developer

**Tasks:**
- [ ] Write `README.md` (complete, production-ready)
- [ ] Write `docs/ARCHITECTURE.md`
- [ ] Write `docs/WORKING_LOGIC.md`
- [ ] Write `docs/HACKATHON_ROADMAP.md` (this file)
- [ ] Add code comments inside `index.html` at each major section
- [ ] Git commit all documentation

**Checkpoint:** All docs complete, committed.

---

#### ⏰ Hour 22 — GitHub Repository & GitHub Pages (21:00–22:00)

**Owner:** Data Developer or Frontend Developer

**Tasks:**
- [ ] `git add .` → `git commit -m "feat: complete EquiFlow hackathon prototype"`
- [ ] Create GitHub repo: `equiflow-prototype`
- [ ] `git remote add origin https://github.com/Equiflow/equiflow-prototype.git`
- [ ] `git push -u origin main`
- [ ] Enable GitHub Pages: Settings → Pages → Branch: main → /src folder
- [ ] Verify live URL: `https://Equiflow.github.io/equiflow-prototype/`
- [ ] Test live URL in incognito window

**Checkpoint:** Live demo link working.

---

#### ⏰ Hour 23 — Pitch Deck (22:00–23:00)

**Owner:** Pitch Writer + Designer | **Tool:** Canva / Google Slides

**Slides structure (10 slides, 3 min pitch):**
- [ ] **Slide 1:** Title — EquiFlow logo, tagline, team name
- [ ] **Slide 2:** Problem — The ₹42.8L invisible NPL crisis
- [ ] **Slide 3:** Market — 15 crore MFI borrowers in India, ₹3.5L crore portfolio
- [ ] **Slide 4:** Solution — "EquiFlow turns irregular income into structured solvency"
- [ ] **Slide 5:** How it works — 4-step diagram (Borrow → Stress Detect → Restructure → Recover)
- [ ] **Slide 6:** Demo screenshot — Dashboard with Ramesh Patel's cash flow chart
- [ ] **Slide 7:** XAI — "Not a black box. Every decision is explained."
- [ ] **Slide 8:** Impact — 21% restructured (prevented NPL), ₹9.0L saved from write-off
- [ ] **Slide 9:** Roadmap — Production architecture, ML model, SMS API, RBI integration
- [ ] **Slide 10:** Team — Names, roles, contact

**Checkpoint:** Pitch deck complete, 3-min rehearsal done.

---

#### ⏰ Hour 24 — Final Testing & Buffer (23:00–24:00)

**Owner:** Entire team

**Tasks:**
- [ ] Full demo walkthrough (simulate a judge's experience):
  1. Open prototype
  2. Select Ramesh Patel
  3. Explain cash flow chart (stress months highlighted)
  4. Move slider to Aggressive
  5. Click Generate → show loading → reveal schedule
  6. Switch to Table tab → show delta column
  7. Click Simulate Weather Shock → chart drops
  8. Click Approve → show SMS toast
  9. Explain XAI evidence cards
- [ ] Fix any last-minute bugs
- [ ] Final commit + push
- [ ] Share demo link with team
- [ ] Rehearse pitch 2 more times

**Checkpoint:** ✅ Ready to present.

---

## 🏗️ Build Dependencies & Risks

| Risk | Probability | Mitigation |
|---|---|---|
| CDN unavailable (Babel/React) | Low | Pre-download CDN files as fallback |
| SVG chart tooltips glitching on Firefox | Medium | Test early (Hour 11), use `getBoundingClientRect()` |
| Recharts UMD conflict | High | **Avoided** — we use custom SVG charts |
| Time overrun on charts | High | Hour 11 is critical path — start early |
| No internet for GitHub Pages | Low | Share file:// link as backup demo |

---

## 📊 Team Roles & Responsibilities

| Role | Hours | Key Deliverables |
|---|---|---|
| **Frontend Lead** | Full 24h | index.html, all components, CSS, SVG charts |
| **Data / Logic Dev** | Hours 2–14, 21 | DATA schema, EMI algorithm, XAI logic, docs |
| **Designer** | Hours 3, 19–20 | Color system, wireframe, responsive fixes |
| **Pitch Writer** | Hours 1–2, 21–23 | README, docs, pitch deck, demo script |

---

## 🎯 Judging Criteria Alignment

| Criteria | How EquiFlow Addresses It |
|---|---|
| **Innovation** | Dynamic EMI restructuring is novel vs. traditional rigid MFI scheduling |
| **Impact** | Prevents NPL for India's 15 crore MFI borrowers |
| **Technical Execution** | React 18, custom SVG charts, XAI engine, zero dependencies |
| **UX / Design** | Premium dark fintech dashboard, responsive, micro-animations |
| **Completeness** | Fully working prototype, 3 borrowers, all features functional |
| **Presentation** | XAI transparency, clear demo flow, documented architecture |

---

## 💡 Pitch Key Messages

> **"Every month, MFIs mark thousands of farmers as defaulters — not because they can't pay, but because they're forced to pay during the one month they have nothing. EquiFlow fixes that."**

> **"We don't just give a loan. We give a loan that breathes with the borrower's life."**

> **"91% of Ramesh's defaults are predictable. We predict them, restructure automatically, and save the loan — before the NPA is even created."**

---

## ✅ Definition of Done

The hackathon submission is complete when:

- [x] `src/index.html` opens in browser with no errors
- [x] All 3 borrowers switch correctly
- [x] Cash-flow chart renders with stress zones and hover tooltips
- [x] Slider adjusts schedule values
- [x] Generate button shows loading state and reveals colored bars
- [x] Weather shock reduces chart values and shows ⚡ badge
- [x] Approve button locked until schedule generated
- [x] All toast notifications fire correctly
- [x] XAI evidence cards update per borrower
- [x] README.md, ARCHITECTURE.md, WORKING_LOGIC.md complete
- [x] GitHub repo created and code pushed
- [x] GitHub Pages live URL working
- [x] Pitch deck ready (10 slides)
- [x] 3-minute demo rehearsed twice
