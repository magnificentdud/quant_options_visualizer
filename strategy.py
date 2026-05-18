# strategy.py
from dataclasses import dataclass, asdict
from typing import List, Dict
import numpy as np

from bsm import option_price, greeks


@dataclass
class OptionLeg:
    leg_type: str      # "Call" or "Put"
    position: str      # "Long" or "Short"
    strike: float
    expiry_days: int
    quantity: int      # number of contracts (positive integer)

    def sign(self) -> int:
        return 1 if self.position.lower() == "long" else -1

    def is_call(self) -> bool:
        return self.leg_type.lower() == "call"


def legs_to_dicts(legs: List[OptionLeg]) -> List[Dict]:
    return [asdict(l) for l in legs]


def price_leg_grid(leg: OptionLeg, S_grid, T_years, r, sigma):
    """
    Price and P&L for a single leg over S_grid and T_years (scalar).
    Returns price, pnl arrays.
    """
    is_call = leg.is_call()
    T = T_years
    K = leg.strike
    S = S_grid

    price = option_price(S, K, T, r, sigma, is_call=is_call)
    # Assume initial premium at current spot S0 (middle of grid)
    S0 = float(S_grid[len(S_grid) // 2])
    init_price = option_price(S0, K, T_years, r, sigma, is_call=is_call)
    pnl = (price - init_price) * leg.sign() * leg.quantity * 100.0
    return price, pnl


def greeks_leg_grid(leg: OptionLeg, S_grid, T_years, r, sigma):
    is_call = leg.is_call()
    g = greeks(S_grid, leg.strike, T_years, r, sigma, is_call=is_call)
    sign = leg.sign() * leg.quantity * 100.0
    return {
        k: v * sign for k, v in g.items() if k in ["delta", "gamma", "vega", "theta", "rho"]
    }


def total_pnl_and_greeks(
    legs: List[OptionLeg],
    S_grid,
    T_years,
    r,
    sigma,
):
    """
    Aggregate P&L and Greeks over all legs for a given S_grid and T_years.
    """
    total_pnl = np.zeros_like(S_grid, dtype=float)
    leg_pnls = []

    total_delta = np.zeros_like(S_grid, dtype=float)
    total_gamma = np.zeros_like(S_grid, dtype=float)
    total_vega = np.zeros_like(S_grid, dtype=float)
    total_theta = np.zeros_like(S_grid, dtype=float)

    for leg in legs:
        _, pnl = price_leg_grid(leg, S_grid, T_years, r, sigma)
        leg_pnls.append(pnl)
        total_pnl += pnl

        g = greeks_leg_grid(leg, S_grid, T_years, r, sigma)
        total_delta += g["delta"]
        total_gamma += g["gamma"]
        total_vega += g["vega"]
        total_theta += g["theta"]

    return {
        "total_pnl": total_pnl,
        "leg_pnls": leg_pnls,
        "delta": total_delta,
        "gamma": total_gamma,
        "vega": total_vega,
        "theta": total_theta,
    }


def total_pnl_surface(legs: List[OptionLeg], S_grid, T_days_grid, r, sigma):
    """
    3D P&L surface over S_grid and T_days_grid.
    Returns Z matrix of shape (len(T_days_grid), len(S_grid)).
    """
    Z = np.zeros((len(T_days_grid), len(S_grid)), dtype=float)
    for i, d in enumerate(T_days_grid):
        T_years = max(d, 1) / 365.0  # avoid zero
        res = total_pnl_and_greeks(legs, S_grid, T_years, r, sigma)
        Z[i, :] = res["total_pnl"]
    return Z


# Preset strategies (up to 6 legs)
def preset_long_call(spot=100, days=30):
    return [
        OptionLeg("Call", "Long", strike=spot, expiry_days=days, quantity=1),
    ]


def preset_long_put(spot=100, days=30):
    return [
        OptionLeg("Put", "Long", strike=spot, expiry_days=days, quantity=1),
    ]


def preset_straddle(spot=100, days=30):
    return [
        OptionLeg("Call", "Long", strike=spot, expiry_days=days, quantity=1),
        OptionLeg("Put", "Long", strike=spot, expiry_days=days, quantity=1),
    ]


def preset_strangle(spot=100, days=30, width=10):
    return [
        OptionLeg("Call", "Long", strike=spot + width, expiry_days=days, quantity=1),
        OptionLeg("Put", "Long", strike=spot - width, expiry_days=days, quantity=1),
    ]


def preset_bull_call_spread(spot=100, days=30, width=10):
    return [
        OptionLeg("Call", "Long", strike=spot, expiry_days=days, quantity=1),
        OptionLeg("Call", "Short", strike=spot + width, expiry_days=days, quantity=1),
    ]


def preset_bear_put_spread(spot=100, days=30, width=10):
    return [
        OptionLeg("Put", "Long", strike=spot, expiry_days=days, quantity=1),
        OptionLeg("Put", "Short", strike=spot - width, expiry_days=days, quantity=1),
    ]


def preset_iron_condor(spot=100, days=30, width=10, wings=20):
    return [
        OptionLeg("Call", "Short", strike=spot + width, expiry_days=days, quantity=1),
        OptionLeg("Call", "Long", strike=spot + wings, expiry_days=days, quantity=1),
        OptionLeg("Put", "Short", strike=spot - width, expiry_days=days, quantity=1),
        OptionLeg("Put", "Long", strike=spot - wings, expiry_days=days, quantity=1),
    ]


def preset_butterfly(spot=100, days=30, width=10):
    return [
        OptionLeg("Call", "Long", strike=spot - width, expiry_days=days, quantity=1),
        OptionLeg("Call", "Short", strike=spot, expiry_days=days, quantity=2),
        OptionLeg("Call", "Long", strike=spot + width, expiry_days=days, quantity=1),
    ]


PRESETS = {
    "Long Call": preset_long_call,
    "Long Put": preset_long_put,
    "Straddle": preset_straddle,
    "Strangle": preset_strangle,
    "Bull Call Spread": preset_bull_call_spread,
    "Bear Put Spread": preset_bear_put_spread,
    "Iron Condor": preset_iron_condor,
    "Butterfly": preset_butterfly,
}
