# bsm.py
import numpy as np
from scipy.stats import norm


def _d1(S, K, T, r, sigma):
    return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))


def _d2(S, K, T, r, sigma):
    return _d1(S, K, T, r, sigma) - sigma * np.sqrt(T)


def option_price(S, K, T, r, sigma, is_call=True):
    """
    Black-Scholes price for European call/put.
    S: spot
    K: strike
    T: time to expiry in years
    r: risk-free rate (annual, continuous)
    sigma: volatility (annual)
    is_call: True for call, False for put
    """
    S = np.asarray(S, dtype=float)
    K = np.asarray(K, dtype=float)
    T = np.asarray(T, dtype=float)
    r = np.asarray(r, dtype=float)
    sigma = np.asarray(sigma, dtype=float)

    # Handle T = 0 or sigma = 0 → intrinsic value
    intrinsic_call = np.maximum(S - K, 0.0)
    intrinsic_put = np.maximum(K - S, 0.0)

    # Broadcast
    price = np.where(
        (T <= 0.0) | (sigma <= 0.0),
        intrinsic_call if is_call else intrinsic_put,
        np.nan
    )

    mask = (T > 0.0) & (sigma > 0.0)
    if np.any(mask):
        S_m = S[mask]
        K_m = K[mask]
        T_m = T[mask]
        r_m = r[mask]
        sigma_m = sigma[mask]

        d1 = _d1(S_m, K_m, T_m, r_m, sigma_m)
        d2 = d1 - sigma_m * np.sqrt(T_m)

        if is_call:
            p = S_m * norm.cdf(d1) - K_m * np.exp(-r_m * T_m) * norm.cdf(d2)
        else:
            p = K_m * np.exp(-r_m * T_m) * norm.cdf(-d2) - S_m * norm.cdf(-d1)

        price[mask] = p

    return price


def greeks(S, K, T, r, sigma, is_call=True):
    """
    Returns dict with delta, gamma, vega, theta, rho.
    Theta is per year; you can divide by 365 for daily.
    """
    S = np.asarray(S, dtype=float)
    K = np.asarray(K, dtype=float)
    T = np.asarray(T, dtype=float)
    r = np.asarray(r, dtype=float)
    sigma = np.asarray(sigma, dtype=float)

    # Initialize
    delta = np.zeros_like(S, dtype=float)
    gamma = np.zeros_like(S, dtype=float)
    vega = np.zeros_like(S, dtype=float)
    theta = np.zeros_like(S, dtype=float)
    rho = np.zeros_like(S, dtype=float)

    # Handle T = 0 or sigma = 0: greeks mostly 0, delta = sign of intrinsic
    intrinsic_call = np.maximum(S - K, 0.0)
    intrinsic_put = np.maximum(K - S, 0.0)
    intrinsic = intrinsic_call if is_call else intrinsic_put

    mask_edge = (T <= 0.0) | (sigma <= 0.0)
    if np.any(mask_edge):
        if is_call:
            delta[mask_edge] = np.where(S[mask_edge] > K[mask_edge], 1.0, 0.0)
        else:
            delta[mask_edge] = np.where(S[mask_edge] < K[mask_edge], -1.0, 0.0)
        # gamma, vega, theta, rho remain 0 on edge

    mask = (T > 0.0) & (sigma > 0.0)
    if np.any(mask):
        S_m = S[mask]
        K_m = K[mask]
        T_m = T[mask]
        r_m = r[mask]
        sigma_m = sigma[mask]

        d1 = _d1(S_m, K_m, T_m, r_m, sigma_m)
        d2 = d1 - sigma_m * np.sqrt(T_m)

        pdf_d1 = norm.pdf(d1)
        cdf_d1 = norm.cdf(d1)
        cdf_minus_d1 = norm.cdf(-d1)
        cdf_d2 = norm.cdf(d2)
        cdf_minus_d2 = norm.cdf(-d2)

        if is_call:
            delta_m = cdf_d1
            rho_m = K_m * T_m * np.exp(-r_m * T_m) * cdf_d2
        else:
            delta_m = cdf_d1 - 1.0
            rho_m = -K_m * T_m * np.exp(-r_m * T_m) * cdf_minus_d2

        gamma_m = pdf_d1 / (S_m * sigma_m * np.sqrt(T_m))
        vega_m = S_m * pdf_d1 * np.sqrt(T_m)
        # Theta (per year)
        if is_call:
            theta_m = (
                -S_m * pdf_d1 * sigma_m / (2.0 * np.sqrt(T_m))
                - r_m * K_m * np.exp(-r_m * T_m) * cdf_d2
            )
        else:
            theta_m = (
                -S_m * pdf_d1 * sigma_m / (2.0 * np.sqrt(T_m))
                + r_m * K_m * np.exp(-r_m * T_m) * cdf_minus_d2
            )

        delta[mask] = delta_m
        gamma[mask] = gamma_m
        vega[mask] = vega_m
        theta[mask] = theta_m
        rho[mask] = rho_m

    return {
        "delta": delta,
        "gamma": gamma,
        "vega": vega,
        "theta": theta,
        "rho": rho,
        "intrinsic": intrinsic,
    }


if __name__ == "__main__":
    # Simple sanity checks
    S = 100
    K = 100
    T = 30 / 365.0
    r = 0.05
    sigma = 0.2

    call_price = option_price(S, K, T, r, sigma, is_call=True)
    put_price = option_price(S, K, T, r, sigma, is_call=False)
    call_greeks = greeks(S, K, T, r, sigma, is_call=True)
    put_greeks = greeks(S, K, T, r, sigma, is_call=False)

    print("=== BSM Test Cases ===")
    print(f"Call price (ATM, 1M, 20% vol): {call_price:.4f}")
    print(f"Put price  (ATM, 1M, 20% vol): {put_price:.4f}")
    print("Call delta, gamma, vega, theta/365, rho:")
    print(
        call_greeks["delta"],
        call_greeks["gamma"],
        call_greeks["vega"],
        call_greeks["theta"] / 365.0,
        call_greeks["rho"],
    )
    print("Put delta, gamma, vega, theta/365, rho:")
    print(
        put_greeks["delta"],
        put_greeks["gamma"],
        put_greeks["vega"],
        put_greeks["theta"] / 365.0,
        put_greeks["rho"],
    )
