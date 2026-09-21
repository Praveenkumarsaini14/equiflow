# EquiFlow — AI-Powered Microfinance Solvency & Dynamic Restructuring

<div align="center">

![EquiFlow Banner](https://img.shields.io/badge/EquiFlow-AI%20Microfinance%20Dashboard-10b981?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cG9seWxpbmUgcG9pbnRzPSIyMiA3IDEzLjUgMTUuNSA4LjUgMTAuNSAyIDE3IiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjIuNSIvPjwvc3ZnPg==)

[![Hackathon](https://img.shields.io/badge/Hackathon-Fintech%20%2F%20MFI%20Innovation-f59e0b?style=flat-square)](https://github.com/Equiflow/equiflow-prototype)
[![Status](https://img.shields.io/badge/Status-Live%20Prototype-34d399?style=flat-square)](https://equiflow.github.io/equiflow-prototype/)
[![Tech](https://img.shields.io/badge/Tech-React%2018%20%7C%20SVG%20Charts%20%7C%20XAI-22d3ee?style=flat-square)](#tech-stack)
[![License](https://img.shields.io/badge/License-MIT-a78bfa?style=flat-square)](LICENSE)

**A visually stunning, fully interactive AI dashboard for MFI underwriters managing borrowers with irregular and seasonal income cycles.**

[🚀 Live Demo](#live-demo) · [📖 Architecture](docs/ARCHITECTURE.md) · [⚙️ Working & Logic](docs/WORKING_LOGIC.md) · [🏁 24h Roadmap](docs/HACKATHON_ROADMAP.md)

</div>

---

## 🎯 Problem Statement

Microfinance Institutions (MFIs) serving rural India disburse loans to farmers, artisans, and daily-wage workers whose income is **irregular, seasonal, and highly volatile**. Traditional rigid EMI schedules create **preventable defaults** during lean periods — pushing borrowers into NPL (Non-Performing Loan) categories even when they are fundamentally solvent.

**EquiFlow solves this by:**
- Predicting monthly cash-flow stress windows per borrower
- Dynamically restructuring EMI schedules around harvest cycles, festival seasons, and income shocks
- Providing explainable AI (XAI) reasoning for every restructuring decision

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🧑‍🌾 **Borrower Profiles** | 3 archetypes: Seasonal Farmer, Handicraft Artisan, Urban Driver |
| 📊 **SVG Cash-Flow Chart** | 12-month area chart with stress zone highlighting & hover tooltips |
| ⚡ **Dynamic Restructuring Engine** | Flex tolerance slider (Low / Balanced / Aggressive) |
| 🤖 **XAI Evidence Cards** | 4 explainable AI signals per borrower recommendation |
| 🌩️ **Weather Shock Simulation** | Q3 cash drops 65% — AI auto-recalculates recovery curve |
| 📋 **Repayment Comparison** | Bar chart + table: Standard Plan vs EquiFlow Dynamic Plan |
| ✅ **Approve & Send SMS** | One-click approval + SMS agreement trigger |
| 📄 **Export Audit PDF** | Underwriter audit trail generation |

---

## 🖥️ Live Demo

> Open `src/index.html` directly in any modern browser — **zero build step, zero server needed.**

```bash
git clone https://github.com/Equiflow/equiflow-prototype.git
cd equiflow-prototype
# Simply open src/index.html in Chrome/Edge/Firefox
start src/index.html        # Windows
open src/index.html         # macOS
xdg-open src/index.html     # Linux
```

---

## 🗂️ Repository Structure

```
equiflow-prototype/
│
├── 📄 src/
│   └── index.html              # Complete self-contained React app (single file)
│
├── 📚 docs/
│   ├── ARCHITECTURE.md         # System design, component tree, data flow
│   ├── WORKING_LOGIC.md        # Step-by-step logic & component interaction
│   └── HACKATHON_ROADMAP.md    # 24-hour hour-by-hour sprint plan
│
├── 🎨 assets/
│   └── screenshots/
│       └── dashboard_preview.png
│
├── 📋 README.md                # This file
├── 🔒 .gitignore
└── 📜 LICENSE
```

---

## 🛠️ Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| **UI Framework** | React 18 (CDN UMD) | Component model, state management |
| **JSX Transpiler** | Babel Standalone 7.23 | In-browser JSX — zero build tooling |
| **Charts** | Custom SVG (hand-crafted) | Zero dependency, full control, tooltips |
| **Styling** | Vanilla CSS + Google Fonts (Inter) | Dark fintech aesthetic, glassmorphism |
| **Icons** | Inline SVG | No icon library dependency |
| **Fonts** | Inter (Google Fonts) | Premium, modern typography |
| **Deployment** | GitHub Pages | Instant static hosting |

---

## 👤 Borrower Archetypes

### Borrower A — Ramesh Patel (Seasonal Cotton Farmer)
- **Location:** Vidarbha, Maharashtra
- **Risk Profile:** `SEASONAL` — severe cash dip May–Aug, 4.2× peak in Oct–Dec
- **Loan:** ₹50,000 | Base EMI: ₹4,800/mo | Credit Score: 712

### Borrower B — Sunita Devi (Rural Handicrafts Artisan)
- **Location:** Jaipur, Rajasthan
- **Risk Profile:** `ERRATIC` — unpredictable weekly inflows, steady median
- **Loan:** ₹35,000 | Base EMI: ₹3,400/mo | Credit Score: 681

### Borrower C — Vikas Kumar (Urban Auto Driver)
- **Location:** Lucknow, Uttar Pradesh
- **Risk Profile:** `SHOCK` — stable income with one-time vehicle repair shock
- **Loan:** ₹28,000 | Base EMI: ₹2,800/mo | Credit Score: 748

---

## 🔄 How the Restructuring Engine Works

```
Borrower Selected
      │
      ▼
Cash-Flow Data Loaded (12-month projection)
      │
      ▼
Stress Detection → Months where Cash < EMI flagged
      │
      ▼
Flex Tolerance Applied (Low=0.75× / Balanced=1× / Aggressive=1.25×)
      │
      ▼
Dynamic EMI Schedule Generated:
  • Interest-Only months  → cash < 20% of EMI
  • Reduced months        → cash < EMI but > 40%
  • Normal months         → cash ≥ EMI
  • Surge months          → cash >> EMI (catch-up payments)
      │
      ▼
XAI Evidence Cards → Explain WHY each change was made
      │
      ▼
Underwriter Reviews → Approves → SMS sent to borrower
```

---

## 🚀 Running Locally

```bash
# Clone
git clone https://github.com/Equiflow/equiflow-prototype.git
cd equiflow-prototype

# Run (Option 1 — Direct open)
start src/index.html

# Run (Option 2 — Python local server, recommended for CDN resources)
python -m http.server 8080 --directory src
# Then open: http://localhost:8080

# Run (Option 3 — Node http-server)
npx http-server src -p 8080
# Then open: http://localhost:8080
```

---

## 🏆 Hackathon Deliverables

| # | Deliverable | Status |
|---|---|---|
| 1 | Working interactive prototype | ✅ Complete |
| 2 | 3 borrower personas with real data | ✅ Complete |
| 3 | AI restructuring engine with XAI | ✅ Complete |
| 4 | Stress zone visualisation | ✅ Complete |
| 5 | Weather shock simulation | ✅ Complete |
| 6 | Underwriter action panel | ✅ Complete |
| 7 | Portfolio risk overview | ✅ Complete |
| 8 | Architecture documentation | ✅ Complete |

See the full [24-Hour Build Roadmap →](docs/HACKATHON_ROADMAP.md)

---

## 📈 Portfolio Metrics (Mock Data)

| Metric | Value |
|---|---|
| Total Portfolio Active | ₹42.8 Lakhs |
| Healthy Loans | 74% (312 loans) |
| Restructured / Saved from NPL | 21% (88 loans) |
| Critical Risk | 5% (21 loans) |
| Total Active Borrowers | 421 |

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit: `git commit -m "feat: add your feature"`
4. Push: `git push origin feat/your-feature`
5. Open a Pull Request

---

## 👥 Team

Built with ❤️ during the **Fintech / MFI Innovation Hackathon**

---

## 📜 License

[MIT License](LICENSE) — free to use, modify, and distribute.

---

<div align="center">
<b>EquiFlow</b> — Turning irregular income into structured solvency.<br/>
<i>No borrower left behind due to a rigid EMI calendar.</i>
</div>
