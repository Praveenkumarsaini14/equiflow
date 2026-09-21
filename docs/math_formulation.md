# EquiFlow — Mathematical Formulation & Algorithm Logic

## 1. Net Available Cash Flow (NACF)

The foundation of all EquiFlow calculations is the **Net Available Cash Flow** per period $t$:

$$NACF_t = \max\left(0, \; R_t - (OpEx_t + H_t)\right)$$

Where:
| Symbol | Definition |
|---|---|
| $R_t$ | Gross recorded revenue for period $t$ (from UPI / digital ledger) |
| $OpEx_t$ | Essential operating expenses for period $t$ |
| $H_t$ | Protected household living floor for period $t$ |

> **Why NACF matters**: NACF represents the maximum theoretically available amount for debt service. By computing it before any installment decision, EquiFlow ensures borrowers never sacrifice essential food or working capital to service a loan.

---

## 2. Dynamic Installment Allocation ($P_t$)

The dynamic installment $P_t$ for period $t$ is:

$$P_t = \min\Big(\beta \cdot NACF_t, \; EMI_{\max}\Big)$$

Subject to the floor constraint:

$$P_t \ge P_{\text{floor}} = \alpha \cdot EMI_{\text{target}} \quad \text{where } 0.10 \le \alpha \le 0.30$$

Therefore:

$$P_t = \text{clip}\Big(\beta \cdot NACF_t, \; P_{\text{floor}}, \; EMI_{\max}\Big)$$

Where:
| Symbol | Definition | Typical Value |
|---|---|---|
| $\beta$ | Max fraction of NACF directed to debt service | 0.40 |
| $EMI_{\text{target}}$ | Contracted periodic installment | Amortization formula |
| $EMI_{\max}$ | Ceiling installment (surplus acceleration cap) | $1.5 \times EMI_{\text{target}}$ |
| $\alpha$ | Floor multiplier | 0.20 (20% floor) |
| $P_{\text{floor}}$ | Minimum installment regardless of income | $\alpha \cdot EMI_{\text{target}}$ |

### Parameter Rationale

- **$\alpha = 0.20$**: The 20% floor maintains repayment discipline and covers at minimum the accruing interest in most month scenarios. RBI guidelines suggest 10%–30%.
- **$\beta = 0.40$**: Captures 40% of surplus NACF for loan service, preserving 60% for working capital and household needs.
- **$EMI_{\max} = 1.5 \times$**: Allows surplus collection during harvest windfall without over-extracting from the borrower.

---

## 3. Payment Decomposition

Each period's payment $P_t$ is decomposed into interest and principal:

$$\text{Interest}_t = B_{t-1} \times r$$

$$\text{Principal}_t = \max\Big(0, \; P_t - \text{Interest}_t\Big)$$

$$B_t = \max\Big(0, \; B_{t-1} - \text{Principal}_t\Big)$$

Where:
| Symbol | Definition |
|---|---|
| $B_t$ | Outstanding principal balance at end of period $t$ |
| $r$ | Periodic interest rate: $r = \frac{r_{\text{annual}}}{n}$ where $n$ = periods/year |

---

## 4. Regime Classification

Each period falls into one of three repayment regimes:

| Regime | Condition | Action |
|---|---|---|
| **SURPLUS_ACCELERATION** | $P_t \ge EMI_{\text{target}}$ | Full EMI + excess → principal reduction |
| **ABSORBED_DOWNWARD_SLUMP** | $P_{\text{floor}} < P_t < EMI_{\text{target}}$ | Proportional collection; shortfall deferred |
| **FLOOR_MINIMUM_TRIGGERED** | $P_t = P_{\text{floor}}$ | Minimum floor collected; shortfall deferred |

---

## 5. Dynamic Tenure Adjustment

When installments fall below $EMI_{\text{target}}$, the effective loan tenure extends. EquiFlow caps this extension:

$$T_{\text{revised}} \le T_{\text{contracted}} \times (1 + \lambda_{\max})$$

Where $\lambda_{\max} = 0.35$ (35% maximum extension).

**Revised tenure estimate** after surplus recovery:

$$T_{\text{remaining}} = \frac{\ln\left(\frac{P_t}{P_t - B_t \cdot r}\right)}{\ln(1 + r)}$$

---

## 6. Target EMI — Standard Amortization Formula

The contracted EMI (used as baseline) is calculated using standard amortization:

$$EMI_{\text{target}} = P_0 \cdot \frac{r(1+r)^N}{(1+r)^N - 1}$$

Where:
- $P_0$ = Original principal disbursed
- $r$ = Periodic interest rate
- $N$ = Original contracted tenure (periods)

---

## 7. Shock & Downturn Classifier (SDC)

### Z-Score Computation

$$Z_t = \frac{R_t - \bar{R}_{[t-w, t-1]}}{\sigma_{[t-w, t-1]} + \epsilon}$$

Where:
- $\bar{R}$ = Rolling window mean (window $w = 8$ periods)
- $\sigma$ = Rolling window standard deviation
- $\epsilon = 10^{-9}$ (numerical stability guard)

### Deviation from Cohort Median

$$\delta_t = \frac{R_t - \tilde{R}_{\text{cohort}}}{\tilde{R}_{\text{cohort}} + \epsilon}$$

### Classification Decision Rules

| Priority | Condition | Category |
|---|---|---|
| 1 (highest) | Event flag ∈ {flood, drought, halt, closure, …} | `TRANSIENT_EXOGENOUS_SHOCK` |
| 2 | Consecutive low periods $\ge k$ (default $k=4$) | `STRUCTURAL_DEFAULT_SIGNAL` |
| 3 | $\delta_t \le \delta_{\text{exogenous}}$ AND $Z_t \le -2.0$ | `TRANSIENT_EXOGENOUS_SHOCK` |
| 4 | $\delta_{\text{slump}} \le \delta_t \le 0$ | `TRANSIENT_OPERATIONAL_SLUMP` |
| 5 (default) | $\delta_t > 0$ | `NOMINAL` |

---

## 8. Debt-Service Coverage Ratio (DSCR)

$$DSCR_t = \frac{NACF_t}{P_t}$$

| DSCR Range | Health Classification |
|---|---|
| $DSCR \ge 1.50$ | **STRONG** — Comfortable surplus |
| $1.00 \le DSCR < 1.50$ | **ADEQUATE** — Stable, no immediate concern |
| $0.75 \le DSCR < 1.00$ | **STRESSED** — Under pressure, monitor closely |
| $DSCR < 0.75$ | **CRITICAL** — Escalate immediately |

**Rolling DSCR** (4-period window):

$$\overline{DSCR}_{[t-3,t]} = \frac{1}{4} \sum_{i=t-3}^{t} DSCR_i$$

---

## 9. Portfolio at Risk (PAR)

$$PAR_{n} = \frac{\text{Outstanding principal on loans with} > n \text{ days overdue}}{\text{Total outstanding portfolio}}$$

EquiFlow's design target: **PAR-30 = 0%** by eliminating technical defaults through dynamic scheduling.

---

## 10. Net Present Value (NPV) Comparison

$$NPV_{\text{EquiFlow}} = \sum_{t=1}^{T} \frac{P_t}{(1+r)^t}$$

$$NPV_{\text{Static}} = \sum_{t=1}^{N} \frac{EMI_{\text{target}}}{(1+r)^t} = EMI_{\text{target}} \cdot \frac{1 - (1+r)^{-N}}{r}$$

Since EquiFlow collects surplus during peak periods, $NPV_{\text{EquiFlow}} \ge NPV_{\text{Static}}$ in most scenarios (demonstrated in simulation).

---

## 11. Income Volatility Surface

**Coefficient of Variation (CV)** as a volatility measure:

$$CV_t = \frac{\sigma_{[t-w,t]}}{\bar{R}_{[t-w,t]} + \epsilon}$$

| CV Range | Volatility Flag |
|---|---|
| $CV < 0.20$ | `LOW` — Stable income |
| $0.20 \le CV < 0.40$ | `MODERATE` — Manageable variance |
| $CV \ge 0.40$ | `HIGH` — Requires adaptive scheduling |
