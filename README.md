<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=36&pause=1000&color=10B981&center=true&vCenter=true&width=800&lines=💸+EquiFlow;AI-Powered+Microfinance+Dashboard;Loan+Restructuring+for+the+Other+1.4B" alt="EquiFlow" />

<br/>

![Version](https://img.shields.io/badge/version-1.0.0-10b981?style=for-the-badge&logo=python&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-HTML%2FCSS%2FJS-F7A800?style=for-the-badge&logo=html5&logoColor=white)
![ML](https://img.shields.io/badge/ML-scikit--learn-F97316?style=for-the-badge&logo=scikitlearn&logoColor=white)
![UN SDG](https://img.shields.io/badge/UN_SDG-8%3A_Decent_Work-e11d48?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<br/>

> **1.4 billion people are unbanked. 300 million microfinance borrowers face rigid loan terms that don't match their real income. EquiFlow changes that.**

<br/>

[🌍 The Problem](#-the-problem) · [💡 Solution](#-the-solution) · [🏗️ Architecture](#%EF%B8%8F-architecture) · [🚀 Quick Start](#-quick-start) · [📊 Impact](#-impact-metrics) · [🗺️ Roadmap](#%EF%B8%8F-roadmap)

</div>

---

## 🌍 The Problem

Traditional microfinance institutions (MFIs) enforce **fixed EMI schedules** — same payment, every month, regardless of a borrower's actual cash flow.

For seasonal farmers, gig workers, and rural artisans, this means:

<table>
<tr>
<td align="center">🌧️<br/><b>Defaults in lean seasons</b><br/><sub>Not from inability to repay — just bad timing</sub></td>
<td align="center">📉<br/><b>Credit score damage</b><br/><sub>Cashflow mismatches destroy creditworthiness</sub></td>
<td align="center">🏦<br/><b>MFIs lose good borrowers</b><br/><sub>Rigid policies push viable borrowers to default</sub></td>
</tr>
</table>

The result: a system that **punishes irregular income** rather than accommodating the economic reality of the bottom of the pyramid.

---

## 💡 The Solution

**EquiFlow** is an AI-powered **dynamic loan restructuring engine** that adapts repayment schedules to a borrower's actual cash flow — not the other way around.

| Feature | Description |
|---------|-------------|
| 📊 **Cash-Flow Linked EMI** | Repayments auto-scale with the borrower's real income cycle |
| 🤖 **AI Solvency Prediction** | ML model flags default risk 30 days ahead, enabling proactive intervention |
| 🔄 **Dynamic Restructuring** | Real-time loan restructuring recommendations to prevent defaults |
| 📈 **Seasonal Income Modeling** | Built to handle 4× revenue swings (monsoon ↔ harvest season) |
| 🧮 **Actuarial Math Engine** | DCF-based repayment optimization that keeps MFIs solvent while protecting borrowers |
| 🧑‍💼 **MFI Officer Dashboard** | Clean HTML/JS dashboard for loan officers to monitor and act on AI recommendations |

---

## 🏗️ Architecture

```
┌───────────────────────────────────────────────────────┐
│                   EquiFlow Dashboard                  │
│            (HTML5 + CSS3 + Vanilla JS UI)             │
│   ┌─────────────────────────────────────────────┐    │
│   │  Borrower Profile  │  EMI Timeline  │  Alerts│    │
│   └────────────────────┴────────────────┴────────┘    │
└──────────────────────────┬────────────────────────────┘
                           │  REST / JSON API
┌──────────────────────────▼────────────────────────────┐
│                 Python Backend Engine                 │
│                                                       │
│   ┌─────────────────┐    ┌──────────────────────┐    │
│   │  Cash-Flow      │    │  AI Solvency Model   │    │
│   │  Analyzer       │    │  (Random Forest /    │    │
│   │                 │    │   Gradient Boost)    │    │
│   └────────┬────────┘    └──────────┬───────────┘    │
│            │                        │                  │
│   ┌────────▼────────────────────────▼───────────┐    │
│   │      Dynamic Restructuring Calculator        │    │
│   │  EMI_t = (P·r·(1+r)^n / (1+r)^n-1) × CF_t  │    │
│   └─────────────────────────────────────────────┘    │
│                                                       │
│   ┌─────────────────────────────────────────────┐    │
│   │            Data Pipeline                     │    │
│   │   Borrower records → Feature engineering     │    │
│   │   → Model inference → Recommendation engine  │    │
│   └─────────────────────────────────────────────┘    │
└───────────────────────────────────────────────────────┘
```

---

## 🧮 Mathematical Model

The repayment engine combines actuarial finance with ML-driven cash flow prediction:

**Base EMI Formula (Standard Loan):**

```
EMI = P × r × (1+r)^n
      ─────────────────
         (1+r)^n − 1
```

**EquiFlow Dynamic Adjustment:**

```
EMI_t = EMI_base × CF_factor_t
```

Where `CF_factor_t` is a cash-flow multiplier derived from the borrower's income prediction model — ranging from `0.4` (severe lean season) to `1.6` (peak harvest), while keeping total NPV of repayments constant.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | HTML5, CSS3, JavaScript | Interactive loan officer dashboard |
| **Backend** | Python 3.11+ | Business logic & API layer |
| **ML Models** | scikit-learn, statsmodels | Solvency prediction, income forecasting |
| **Math Engine** | NumPy, SciPy | Actuarial calculations, optimization |
| **Visualization** | Plotly / Chart.js | EMI timelines, cash flow charts |
| **Data Storage** | CSV / SQLite | Borrower records & history |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/Praveenkumarsaini14/equiflow.git
cd equiflow

# Install dependencies
pip install -r requirements.txt

# Launch the backend engine
python src/app.py

# Open the dashboard
# → Open index.html in your browser, or
# → Navigate to http://localhost:8501 if using Streamlit mode
```

### Try a Sample Borrower

```python
from src.engine import EquiFlowEngine

engine = EquiFlowEngine()

borrower = {
    "principal": 50000,       # ₹50,000 loan
    "annual_rate": 0.24,      # 24% interest
    "tenure_months": 12,
    "income_profile": "seasonal_farmer",
    "peak_months": [10, 11, 12, 1],   # harvest season
}

schedule = engine.generate_schedule(borrower)
print(schedule)
# → Dynamic EMI schedule: ₹2,100 (lean) ↔ ₹7,800 (harvest)
```

---

## 🖥️ Screenshots

> *Dashboard screenshots coming soon — follow the repo for updates!*

| View | Description |
|------|-------------|
| 📊 **Borrower Dashboard** | Full loan profile with cash-flow timeline |
| 🤖 **Risk Alert Panel** | AI-generated early warning flags |
| 🔄 **Restructuring View** | Side-by-side: original vs. EquiFlow schedule |
| 📈 **Portfolio Overview** | MFI-level health metrics and default prediction |

---

## 📊 Impact Metrics

<table>
<tr>
<td align="center"><b>🎯 1.4B+</b><br/><sub>Unbanked / underbanked globally</sub></td>
<td align="center"><b>📉 40%</b><br/><sub>Target reduction in microfinance defaults</sub></td>
<td align="center"><b>🌱 300M</b><br/><sub>Active microfinance borrowers who could benefit</sub></td>
<td align="center"><b>🏆 UN SDG 8</b><br/><sub>Decent Work & Economic Growth</sub></td>
</tr>
</table>

---

## 🗺️ Roadmap

| Milestone | Status |
|-----------|--------|
| Core dynamic EMI engine | ✅ Complete |
| AI solvency prediction model | ✅ Complete |
| HTML/JS loan officer dashboard | ✅ Complete |
| Seasonal income modeling | ✅ Complete |
| REST API layer | 🔄 In Progress |
| Mobile-first borrower self-service portal | ⏳ Planned |
| WhatsApp / SMS notification integration | ⏳ Planned |
| Bank API integration (account aggregator) | ⏳ Planned |
| Multi-lender SaaS platform | 🌟 Future |
| Regional language support (Hindi, Tamil, Telugu) | 🌟 Future |

---

## 🤝 Contributing

```bash
# Fork and clone
git clone https://github.com/<your-username>/equiflow.git

# Create a feature branch
git checkout -b feat/my-feature

# Run tests
python -m pytest tests/

# Submit a pull request
```

Issues and PRs are welcome! This project is especially open to contributions from people working in fintech, impact investing, or ML for social good.

---

## 📄 License

[MIT](LICENSE) © 2024 [Praveen Kumar Saini](https://github.com/Praveenkumarsaini14)

<div align="center">
<br/>
<sub>Built for the borrowers who built our world. 💚</sub>
<br/><br/>
<b>If EquiFlow resonates with you, leave a ⭐ and help it reach the people who need it.</b>
</div>
