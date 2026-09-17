# EquiFlow — AI-Powered Microfinance Solvency & Dynamic Restructuring

A visually stunning, fully interactive **single-page web app prototype** for MFI (Microfinance Institution) underwriters and field officers.

## 🚀 Live Demo
Open `index.html` directly in any modern browser — **no server, no build step needed.**

## ✨ Features
- **Borrower Cash-Flow Profiles** for 3 borrower archetypes (Seasonal Farmer, Handicraft Artisan, Urban Driver)
- **12-Month SVG Area Chart** with stress zone highlights and live hover tooltips
- **Dynamic Restructuring Engine** with flex tolerance slider (Low / Balanced / Aggressive)
- **AI Schedule Generation** with animated loading state
- **XAI Evidence Cards** — explainable AI reasoning for each recommendation
- **Weather Shock Simulation** — drops Q3 cash flow by 65% and auto-recalculates recovery curve
- **Repayment Comparison** — bar chart + table toggle (Standard Plan vs EquiFlow Dynamic Plan)
- **Portfolio Risk Distribution** bar
- Toast notification system for all actions

## 🛠 Tech Stack
- **React 18** (via CDN)
- **Babel Standalone** (JSX transpilation in-browser)
- **Custom SVG Charts** (hand-crafted, zero chart library dependency)
- **Vanilla CSS** dark fintech theme (slate-950 base, emerald/cyan accents, glassmorphism)
- **Google Inter** font

## 📁 Structure
```
equiflow/
└── index.html   # Complete self-contained app (all-in-one)
```

## 🤝 Usage
1. Clone the repo: `git clone https://github.com/<your-username>/equiflow.git`
2. Open `index.html` in Chrome / Edge / Firefox
3. Select a borrower from the dropdown
4. Adjust the flex tolerance slider
5. Click **Generate AI Restructured Schedule**
6. Try **Simulate Weather Shock** to test resilience

## 👤 Borrowers
| ID | Name | Type |
|----|------|------|
| A | Ramesh Patel | Seasonal Cotton Farmer |
| B | Sunita Devi | Rural Handicrafts Artisan |
| C | Vikas Kumar | Urban Auto-Rickshaw Driver |

---
Built with ❤️ for MFI underwriters managing irregular & seasonal income cycles.
