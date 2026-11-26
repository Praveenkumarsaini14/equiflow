<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=36&pause=1000&color=10B981&center=true&vCenter=true&width=800&lines=💸+EquiFlow;AI-Powered+Microfinance+Dashboard;Dynamic+Loan+Restructuring+Engine" alt="EquiFlow" />

<br/>

![Version](https://img.shields.io/badge/version-1.0.0-10b981?style=for-the-badge&logo=python&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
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

Traditional microfinance institutions (MFIs) enforce **fixed EMI schedules** — the same payment, every period, regardless of a borrower's actual cash flow.

For seasonal farmers, gig workers, and rural artisans, this causes:

<table>
<tr>
<td align="center">🌧️<br/><b>Defaults in lean seasons</b><br/><sub>Not from inability to repay — just cash-flow timing</sub></td>
<td align="center">📉<br/><b>Credit score damage</b><br/><sub>Cash-flow mismatches destroy creditworthiness</sub></td>
<td align="center">🏦<br/><b>MFIs lose good borrowers</b><br/><sub>Rigid policies push viable borrowers into default</sub></td>
</tr>
</table>

---

## 💡 The Solution

**EquiFlow** is an AI-powered **Adaptive Repayment Engine (ARE)** and microfinance dashboard that dynamically adjusts loan installments to match a borrower's Net Available Cash Flow (`NACF`).

| Feature | Module | Description |
|---------|--------|-------------|
| 📊 **Adaptive Repayment Engine** | `src/engine.py` | `AdaptiveRepaymentEngine` dynamically scales EMIs between a contractual floor (`α × EMI_target`) and ceiling (`β × NACF_t`) |
| 🤖 **Risk & Shock Classifier** | `src/classifier.py` | `BorrowerRiskProfile` classifies income shocks and downturns for proactive intervention |
| 📈 **Portfolio Simulation** | `src/simulator.py` | `EquiFlowSimulator` compares static EMI vs. EquiFlow repayment curves across seasonal cycles |
| 🧮 **Portfolio & Risk Metrics** | `src/metrics.py` | Evaluates PAR30, NPV, DSCR health, interest saved, and tenure delta |
| 🧑‍💼 **Interactive Dashboard** | `ui/app.py` | Streamlit + Plotly dark-theme dashboard for loan officers and stakeholders |
| 🌐 **Static Web Prototype** | `index.html` | Standalone HTML/CSS/JS showcase interface |

---

## 🏗️ Architecture

```text
┌───────────────────────────────────────────────────────┐
│              EquiFlow Interactive Dashboard           │
│         Streamlit + Plotly (ui/app.py) / index.html   │
└──────────────────────────┬────────────────────────────┘
                           │
┌──────────────────────────▼────────────────────────────┐
│               Python Core Engine (src/)               │
│                                                       │
│   ┌─────────────────┐    ┌──────────────────────┐    │
│   │  EquiFlow       │    │  BorrowerRiskProfile │    │
│   │  Simulator      │    │  (src/classifier.py) │    │
│   │  (simulator.py) │    └──────────┬───────────┘    │
│   └────────┬────────┘               │                 │
│            ▼                        ▼                 │
│   ┌─────────────────────────────────────────────┐    │
│   │       AdaptiveRepaymentEngine (engine.py)    │    │
│   │  NACF_t = max(0, R_t - (OpEx_t + H_t))       │    │
│   │  P_t    = clip(β × NACF_t, P_floor, EMI_max) │    │
│   └──────────────────────┬──────────────────────┘    │
│                          ▼                            │
│   ┌─────────────────────────────────────────────┐    │
│   │         Portfolio Metrics (metrics.py)       │    │
│   │     PAR30 · NPV · DSCR · Interest Saved      │    │
│   └─────────────────────────────────────────────┘    │
└───────────────────────────────────────────────────────┘
```

---

## 🧮 Mathematical Model

The `AdaptiveRepaymentEngine` (`src/engine.py`) computes each period's optimal installment from verified Net Available Cash Flow (`NACF_t`):

```text
NACF_t  = max(0, R_t - (OpEx_t + H_t))
P_floor = α × EMI_target        (α ∈ [0.10, 0.30], default 0.20)
P_t     = clip(β × NACF_t, P_floor, EMI_max)   (β ∈ [0.30, 0.60], default 0.40)
```

- **Lean periods:** Payment drops to `P_floor`, preventing technical default.
- **Surplus periods:** When `surplus_accelerate=True`, excess `NACF_t` accelerates principal payoff, reducing total interest and tenure.
- **Tenure guard:** `max_tenure_multiplier` (default `1.35`) enforces a 35% extension cap.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Dashboard UI** | Streamlit, Plotly, HTML5/CSS3/JS (`index.html`) |
| **Backend & Simulation** | Python 3.11+, Pandas, NumPy |
| **ML & Risk Modeling** | scikit-learn |
| **Testing** | pytest, pytest-cov (`tests/`) |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- `pip`

### Installation & Launch

```bash
# Clone the repository
git clone https://github.com/Praveenkumarsaini14/equiflow.git
cd equiflow

# Install dependencies
pip install -r requirements.txt

# Launch the Streamlit interactive dashboard
streamlit run ui/app.py
```

### Using `AdaptiveRepaymentEngine` in Python

```python
from src.engine import AdaptiveRepaymentEngine

engine = AdaptiveRepaymentEngine(
    alpha=0.20,                  # 20% minimum EMI floor
    beta=0.40,                   # Up to 40% of NACF allocated to debt service
    max_tenure_multiplier=1.35,  # 35% max tenure extension cap
    surplus_accelerate=True,
)

result = engine.evaluate_period(
    period=1,
    revenue=12000.0,
    opex=4000.0,
    living_floor=3500.0,
    target_emi=2500.0,
    unpaid_principal=50000.0,
    rate_per_period=0.02,
    contracted_tenure=24,
)

print(result.allocated_payment, result.status)
```

### Running Tests

```bash
pytest tests/ -v
```

---

## 🖥️ Screenshots

> *Dashboard screenshots coming soon — run `streamlit run ui/app.py` locally to explore the interactive simulation.*

| View | Description |
|------|-------------|
| 📊 **Repayment Curves** | Static EMI vs. EquiFlow dynamic cash-flow repayment timeline |
| 🤖 **Shock Classification** | AI downturn detection and explainable decision cards |
| 📈 **Portfolio Health** | PAR30, DSCR, and NPV comparison across borrower profiles |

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
| `AdaptiveRepaymentEngine` (`src/engine.py`) | ✅ Complete |
| `BorrowerRiskProfile` & `EquiFlowSimulator` | ✅ Complete |
| Streamlit + Plotly dashboard (`ui/app.py`) | ✅ Complete |
| Unit test suite (`tests/`) | ✅ Complete |
| Production REST API wrapper | ⏳ Planned |
| Account Aggregator / bank feed integration | ⏳ Planned |
| Multi-language borrower portal (Hindi, Tamil, Telugu) | 🌟 Future |

---

## 🤝 Contributing

```bash
git clone https://github.com/<your-username>/equiflow.git
git checkout -b feat/my-feature
pytest tests/ -v
```

Issues and PRs are welcome!

---

## 📄 License

[MIT](LICENSE) © 2024 [Praveen Kumar Saini](https://github.com/Praveenkumarsaini14)

<div align="center">
<br/>
<sub>Built for the borrowers who built our world. 💚</sub>
<br/><br/>
<b>If EquiFlow resonates with you, leave a ⭐ and help it reach the people who need it.</b>
</div>
