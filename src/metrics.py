"""
EquiFlow — Risk Metrics Engine
================================
Computes portfolio and borrower-level risk metrics:
  - Debt-Service Coverage Ratio (DSCR)
  - Portfolio at Risk (PAR 30 / PAR 90)
  - Cash-Flow Volatility Surface
  - Dynamic Amortization Forecast
  - Net Present Value (NPV) comparison
"""

import numpy as np
import pandas as pd
from typing import List, Optional
from dataclasses import dataclass


# ─────────────────────────────────────────────
#  Data Containers
# ─────────────────────────────────────────────

@dataclass
class DSCRResult:
    period: int
    nacf: float
    debt_service: float
    dscr: float                 # DSCR = NACF / Debt Service
    health: str                 # "STRONG" ≥1.5, "ADEQUATE" ≥1.0, "STRESSED" <1.0


@dataclass
class PortfolioSnapshot:
    total_loans: int
    total_outstanding: float
    par30_count: int
    par30_amount: float
    par30_pct: float
    par90_count: int
    par90_amount: float
    par90_pct: float
    weighted_dscr: float
    avg_volatility: float


# ─────────────────────────────────────────────
#  Metrics Engine
# ─────────────────────────────────────────────

class RiskMetricsEngine:
    """
    Risk Metrics Engine — computes lender-facing risk analytics.

    Used by the EquiFlow Lender Risk & Audit Cockpit to provide
    real-time, rolling DSCR tracking and portfolio health summaries.
    """

    # ── DSCR Computation ─────────────────────────────────────────────

    @staticmethod
    def compute_dscr_series(
        results_df: pd.DataFrame,
    ) -> pd.DataFrame:
        """
        Compute rolling Debt-Service Coverage Ratio from simulation results.

        DSCR_t = NACF_t / allocated_payment_t

        Parameters
        ----------
        results_df : DataFrame from AdaptiveRepaymentEngine.results_to_dataframe()

        Returns
        -------
        DataFrame with dscr and health columns added
        """
        df = results_df.copy()
        df["dscr"] = np.where(
            df["allocated_payment"] > 0,
            df["nacf"] / df["allocated_payment"],
            np.inf,
        )
        df["dscr_health"] = pd.cut(
            df["dscr"],
            bins=[-np.inf, 1.0, 1.25, 1.50, np.inf],
            labels=["STRESSED", "ADEQUATE", "COMFORTABLE", "STRONG"],
        )
        return df

    @staticmethod
    def rolling_dscr(
        results_df: pd.DataFrame,
        window: int = 4,
    ) -> pd.Series:
        """
        Compute rolling mean DSCR over a sliding window.
        Useful for detecting sustained stress periods.
        """
        dscr = results_df["nacf"] / results_df["allocated_payment"].replace(0, np.nan)
        return dscr.rolling(window=window, min_periods=1).mean()

    # ── Volatility Metrics ────────────────────────────────────────────

    @staticmethod
    def cash_flow_volatility(
        revenue_series: pd.Series,
        window: int = 8,
    ) -> pd.DataFrame:
        """
        Compute rolling volatility statistics for a revenue series.

        Returns rolling mean, std deviation, coefficient of variation (CV),
        and a volatility flag (HIGH if CV > 0.40).
        """
        df = pd.DataFrame({"revenue": revenue_series})
        df["rolling_mean"]  = df["revenue"].rolling(window, min_periods=2).mean()
        df["rolling_std"]   = df["revenue"].rolling(window, min_periods=2).std()
        df["cv"]            = df["rolling_std"] / (df["rolling_mean"] + 1e-9)
        df["volatility_flag"] = df["cv"].apply(
            lambda x: "HIGH" if x > 0.40 else "MODERATE" if x > 0.20 else "LOW"
        )
        return df

    # ── PAR Computation ───────────────────────────────────────────────

    @staticmethod
    def compute_par(
        results_df: pd.DataFrame,
        par_days: int = 30,
        periods_per_year: int = 52,
    ) -> dict:
        """
        Compute Portfolio at Risk for the simulated loan.

        Parameters
        ----------
        results_df      : Simulation results DataFrame
        par_days        : PAR threshold in days (30 or 90)
        periods_per_year: 52 for weekly, 12 for monthly

        Returns
        -------
        dict with par_count, par_pct, par_principal
        """
        days_per_period = 365 / periods_per_year
        par_periods = int(np.ceil(par_days / days_per_period))

        # Flag periods where NACF < floor_emi (technical stress event)
        results_df = results_df.copy()
        results_df["stressed"] = results_df["nacf"] < results_df["floor_emi"]

        # Count consecutive stressed periods beyond PAR threshold
        stressed_runs = (
            results_df["stressed"]
            .groupby((~results_df["stressed"]).cumsum())
            .cumcount() + 1
        )
        par_periods_mask = stressed_runs >= par_periods

        par_count   = int(par_periods_mask.sum())
        par_pct     = par_count / len(results_df) * 100
        par_principal = float(
            results_df.loc[par_periods_mask, "remaining_principal"].sum()
        )

        return {
            f"par{par_days}_period_count": par_count,
            f"par{par_days}_pct": round(par_pct, 2),
            f"par{par_days}_principal_at_risk": round(par_principal, 2),
        }

    # ── NPV Analysis ──────────────────────────────────────────────────

    @staticmethod
    def compute_npv(
        payment_series: pd.Series,
        rate_per_period: float,
    ) -> float:
        """
        Compute Net Present Value of a payment stream.

        NPV = Σ [ P_t / (1 + r)^t ]
        """
        periods = np.arange(1, len(payment_series) + 1)
        discount_factors = 1 / (1 + rate_per_period) ** periods
        return float(np.dot(payment_series.values, discount_factors))

    # ── Amortization Forecast ─────────────────────────────────────────

    @staticmethod
    def project_amortization(
        current_principal: float,
        rate_per_period: float,
        assumed_payment: float,
        max_periods: int = 120,
    ) -> pd.DataFrame:
        """
        Project remaining amortization schedule from current state.

        Returns DataFrame with projected principal, interest, and
        cumulative payments per future period.
        """
        rows = []
        principal = current_principal
        cumulative = 0.0
        period = 1

        while principal > 0.01 and period <= max_periods:
            interest = principal * rate_per_period
            principal_payment = max(0.0, assumed_payment - interest)
            principal = max(0.0, principal - principal_payment)
            cumulative += assumed_payment
            rows.append({
                "projected_period": period,
                "interest": round(interest, 2),
                "principal_payment": round(principal_payment, 2),
                "remaining_principal": round(principal, 2),
                "cumulative_paid": round(cumulative, 2),
            })
            period += 1

        return pd.DataFrame(rows)

    # ── Explainability Decision Card ──────────────────────────────────

    @staticmethod
    def generate_decision_card(
        period: int,
        nacf: float,
        target_emi: float,
        allocated_payment: float,
        cohort_median: float,
        event_flag: str,
        dscr: float,
    ) -> str:
        """
        Generate a human-readable, deterministic XAI decision card
        explaining why a given installment was scaled.

        Returns a plain-English explanation string suitable for display
        to field officers and regulatory auditors.
        """
        pct_of_target = (allocated_payment / target_emi) * 100
        deviation = ((nacf - cohort_median) / (cohort_median + 1e-9)) * 100

        lines = [
            f"[Period {period}] Installment Decision: ₹{allocated_payment:,.0f} "
            f"({pct_of_target:.0f}% of contracted EMI ₹{target_emi:,.0f})",
            "",
            f"• Net Available Cash Flow (NACF): ₹{nacf:,.0f}",
            f"• Cohort Median Revenue: ₹{cohort_median:,.0f} "
            f"(Borrower deviation: {deviation:+.1f}%)",
            f"• Debt-Service Coverage Ratio (DSCR): {dscr:.2f}x",
        ]

        if event_flag and event_flag != "normal":
            lines.append(f"• Verified External Event: '{event_flag}' flagged by field ledger")

        if allocated_payment < target_emi:
            shortfall = target_emi - allocated_payment
            lines.append(
                f"• Installment reduced by ₹{shortfall:,.0f} to match verified NACF. "
                "Shortfall deferred (no penalty) per EquiFlow dynamic schedule agreement."
            )
        elif allocated_payment > target_emi:
            surplus = allocated_payment - target_emi
            lines.append(
                f"• Surplus ₹{surplus:,.0f} above EMI directed to principal acceleration. "
                "Projected tenure reduction applied."
            )
        else:
            lines.append("• Full contracted EMI collected. No schedule adjustment required.")

        lines.append(
            f"\nProjected 90-day DSCR remains {dscr:.2f}x — "
            f"{'viable (>1.0)' if dscr >= 1.0 else 'stressed (<1.0), monitoring escalated'}."
        )

        return "\n".join(lines)
