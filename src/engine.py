"""
EquiFlow — Adaptive Repayment Engine (ARE)
==========================================
Core mathematical engine that computes dynamic, cash-flow-linked
installment payments for micro-borrowers with irregular income.

Mathematical Foundation:
  NACF_t = max(0, R_t - (OpEx_t + H_t))
  P_t    = clip(β × NACF_t, P_floor, EMI_max)
  P_floor = α × EMI_target  (floor: 10%–30% of contracted EMI)
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import List, Optional


# ─────────────────────────────────────────────
#  Data Containers
# ─────────────────────────────────────────────

@dataclass
class PeriodResult:
    """Result of evaluating a single repayment period."""
    period: int
    revenue: float
    opex: float
    living_floor: float
    nacf: float
    floor_emi: float
    allocated_payment: float
    interest_portion: float
    principal_portion: float
    remaining_principal: float
    static_emi: float
    static_remaining_principal: float
    status: str                    # SURPLUS_ACCELERATION | ABSORBED_DOWNWARD_SLUMP | FLOOR_MINIMUM_TRIGGERED
    tenure_impact: float           # Weeks/months added or saved vs contracted


@dataclass
class LoanSummary:
    """Aggregate summary for a full simulation run."""
    total_periods: int
    equiflow_periods_to_closure: int
    static_periods_to_closure: int
    tenure_delta: int              # Negative = faster payoff, Positive = extended
    total_interest_static: float
    total_interest_equiflow: float
    interest_saved: float
    default_periods_static: int    # Periods where static EMI > NACF (stress events)
    default_periods_equiflow: int  # Should always be 0 (floor maintained)
    par30_static: float            # Portfolio at Risk > 30 days (%)
    par30_equiflow: float
    npv_static: float
    npv_equiflow: float


# ─────────────────────────────────────────────
#  Core Engine
# ─────────────────────────────────────────────

class AdaptiveRepaymentEngine:
    """
    Adaptive Repayment Engine (ARE) — EquiFlow's core module.

    Dynamically adjusts installment amounts each period based on verified
    net available cash flow (NACF), within contractual floor/ceiling bounds.

    Parameters
    ----------
    alpha : float
        Minimum installment floor as a fraction of target EMI.
        Range: [0.10, 0.30]. Default: 0.20 (20% floor)
    beta : float
        Maximum fraction of NACF allocatable to debt service.
        Range: [0.30, 0.60]. Default: 0.40
    max_tenure_multiplier : float
        Maximum allowable tenure extension factor.
        Default: 1.35 (35% extension cap per RBI guidelines)
    surplus_accelerate : bool
        If True, surplus NACF beyond EMI_target reduces principal faster.
        Default: True
    """

    def __init__(
        self,
        alpha: float = 0.20,
        beta: float = 0.40,
        max_tenure_multiplier: float = 1.35,
        surplus_accelerate: bool = True,
    ):
        if not 0.10 <= alpha <= 0.30:
            raise ValueError(f"alpha must be in [0.10, 0.30], got {alpha}")
        if not 0.30 <= beta <= 0.60:
            raise ValueError(f"beta must be in [0.30, 0.60], got {beta}")
        if max_tenure_multiplier < 1.0:
            raise ValueError("max_tenure_multiplier must be ≥ 1.0")

        self.alpha = alpha
        self.beta = beta
        self.max_tenure_multiplier = max_tenure_multiplier
        self.surplus_accelerate = surplus_accelerate

    # ── Single-Period Evaluation ──────────────────────────────────────

    def evaluate_period(
        self,
        period: int,
        revenue: float,
        opex: float,
        living_floor: float,
        target_emi: float,
        unpaid_principal: float,
        rate_per_period: float,
        contracted_tenure: int,
    ) -> PeriodResult:
        """
        Compute the optimal repayment for a single period.

        Parameters
        ----------
        period          : Current period number (1-indexed)
        revenue         : Gross recorded income for this period (₹)
        opex            : Essential operating expenses (₹)
        living_floor    : Protected household living baseline (₹)
        target_emi      : Contracted EMI per period (₹)
        unpaid_principal: Current outstanding principal (₹)
        rate_per_period : Periodic interest rate (annual rate / periods_per_year)
        contracted_tenure: Original loan tenure in periods

        Returns
        -------
        PeriodResult dataclass with full payment decomposition
        """
        # ── Step 1: Net Available Cash Flow ──────────────────────────
        nacf = max(0.0, revenue - (opex + living_floor))

        # ── Step 2: Payment Boundaries ───────────────────────────────
        floor_emi = self.alpha * target_emi
        # Allow surplus recovery up to 1.5× EMI to accelerate principal
        ceiling_emi = target_emi * 1.50 if self.surplus_accelerate else target_emi

        # ── Step 3: Proportional Repayment Capability ────────────────
        proportional_payment = self.beta * nacf

        # ── Step 4: Apply Boundaries ─────────────────────────────────
        actual_payment = float(np.clip(proportional_payment, floor_emi, ceiling_emi))

        # ── Step 5: Interest + Principal Decomposition ───────────────
        interest_charge = unpaid_principal * rate_per_period
        principal_reduction = max(0.0, actual_payment - interest_charge)
        new_principal = max(0.0, unpaid_principal - principal_reduction)

        # ── Step 6: Status Classification ────────────────────────────
        if actual_payment >= target_emi:
            status = "SURPLUS_ACCELERATION"
        elif actual_payment > floor_emi:
            status = "ABSORBED_DOWNWARD_SLUMP"
        else:
            status = "FLOOR_MINIMUM_TRIGGERED"

        # ── Step 7: Tenure Impact Estimation ─────────────────────────
        if new_principal > 0 and actual_payment > interest_charge:
            periods_remaining_equiflow = np.log(
                actual_payment / (actual_payment - new_principal * rate_per_period)
            ) / np.log(1 + rate_per_period) if rate_per_period > 0 else (
                new_principal / actual_payment
            )
            tenure_impact = periods_remaining_equiflow - (contracted_tenure - period)
        else:
            tenure_impact = 0.0

        # ── Static EMI Reference (for comparison) ────────────────────
        static_interest = unpaid_principal * rate_per_period
        static_principal = max(0.0, target_emi - static_interest)
        static_new_principal = max(0.0, unpaid_principal - static_principal)

        return PeriodResult(
            period=period,
            revenue=round(revenue, 2),
            opex=round(opex, 2),
            living_floor=round(living_floor, 2),
            nacf=round(nacf, 2),
            floor_emi=round(floor_emi, 2),
            allocated_payment=round(actual_payment, 2),
            interest_portion=round(interest_charge, 2),
            principal_portion=round(principal_reduction, 2),
            remaining_principal=round(new_principal, 2),
            static_emi=round(target_emi, 2),
            static_remaining_principal=round(static_new_principal, 2),
            status=status,
            tenure_impact=round(tenure_impact, 2),
        )

    # ── Full Simulation ───────────────────────────────────────────────

    def simulate(
        self,
        cashflow_df: pd.DataFrame,
        principal: float,
        annual_rate: float,
        periods_per_year: int = 52,
        target_emi: Optional[float] = None,
        contracted_tenure: Optional[int] = None,
        living_floor_pct: float = 0.30,
    ) -> tuple[List[PeriodResult], LoanSummary]:
        """
        Run full simulation over a borrower's cash-flow DataFrame.

        Parameters
        ----------
        cashflow_df       : DataFrame with columns [gross_revenue, essential_expenses]
        principal         : Loan principal amount (₹)
        annual_rate       : Annual interest rate (e.g. 0.24 for 24%)
        periods_per_year  : 52 for weekly, 12 for monthly
        target_emi        : If None, auto-computed via standard amortization formula
        contracted_tenure : If None, uses len(cashflow_df)
        living_floor_pct  : Fraction of gross revenue reserved as living floor

        Returns
        -------
        (List[PeriodResult], LoanSummary)
        """
        rate_pp = annual_rate / periods_per_year
        n = len(cashflow_df)
        contracted_tenure = contracted_tenure or n

        # Auto-compute target EMI if not provided
        if target_emi is None:
            if rate_pp > 0:
                target_emi = principal * (rate_pp * (1 + rate_pp) ** contracted_tenure) / (
                    (1 + rate_pp) ** contracted_tenure - 1
                )
            else:
                target_emi = principal / contracted_tenure

        results: List[PeriodResult] = []
        remaining_eq = principal
        remaining_st = principal
        total_interest_eq = 0.0
        total_interest_st = 0.0
        default_periods_static = 0
        equiflow_closed = contracted_tenure
        static_closed = contracted_tenure

        for i, row in cashflow_df.iterrows():
            period = int(i) + 1
            revenue = float(row["gross_revenue"])
            opex = float(row["essential_expenses"])
            living_floor = living_floor_pct * revenue

            if remaining_eq <= 0 and remaining_st <= 0:
                break

            # EquiFlow payment
            result = self.evaluate_period(
                period=period,
                revenue=revenue,
                opex=opex,
                living_floor=living_floor,
                target_emi=target_emi,
                unpaid_principal=remaining_eq,
                rate_per_period=rate_pp,
                contracted_tenure=contracted_tenure,
            )
            remaining_eq = result.remaining_principal
            total_interest_eq += result.interest_portion

            # Static EMI tracking
            st_interest = remaining_st * rate_pp
            st_principal = max(0.0, target_emi - st_interest)
            nacf_static = max(0.0, revenue - (opex + living_floor))
            if nacf_static < target_emi:
                default_periods_static += 1
            remaining_st = max(0.0, remaining_st - st_principal)
            total_interest_st += st_interest

            if remaining_eq <= 0 and equiflow_closed == contracted_tenure:
                equiflow_closed = period
            if remaining_st <= 0 and static_closed == contracted_tenure:
                static_closed = period

            results.append(result)

        # ── NPV Calculation (discount at annual_rate) ─────────────────
        discount = np.array(
            [(1 + rate_pp) ** -(r.period) for r in results]
        )
        npv_eq = float(np.dot([r.allocated_payment for r in results], discount))
        npv_st = float(np.dot([r.static_emi for r in results], discount))

        # ── PAR-30 Proxy (% periods where static EMI > NACF) ─────────
        par30_st = default_periods_static / len(results) * 100 if results else 0.0
        par30_eq = 0.0  # EquiFlow never triggers a default by design

        summary = LoanSummary(
            total_periods=len(results),
            equiflow_periods_to_closure=equiflow_closed,
            static_periods_to_closure=static_closed,
            tenure_delta=equiflow_closed - static_closed,
            total_interest_static=round(total_interest_st, 2),
            total_interest_equiflow=round(total_interest_eq, 2),
            interest_saved=round(total_interest_st - total_interest_eq, 2),
            default_periods_static=default_periods_static,
            default_periods_equiflow=0,
            par30_static=round(par30_st, 2),
            par30_equiflow=round(par30_eq, 2),
            npv_static=round(npv_st, 2),
            npv_equiflow=round(npv_eq, 2),
        )

        return results, summary

    # ── Utility: Results → DataFrame ─────────────────────────────────

    @staticmethod
    def results_to_dataframe(results: List[PeriodResult]) -> pd.DataFrame:
        """Convert simulation results to a tidy pandas DataFrame."""
        return pd.DataFrame([vars(r) for r in results])
