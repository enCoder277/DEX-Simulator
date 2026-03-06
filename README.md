---

# DEX Simulator — Constant-Product AMM

## Short Description

This is a small constant-product AMM simulator project (formula x * y = k) — the core idea behind DEXes like [Uniswap](https://uniswap.org). The goal is to show how swaps are calculated, how to account for fees, and how slippage grows with increasing trade size. The project contains two Python files: `dex_simulator.py` (main simulator) and `plot_slippage.py` (slippage chart). The simulator uses Decimal for calculation precision and demonstrates scenarios with different trade sizes, including splitting a large swap into smaller parts.

---

## Repo Contents

* `dex_simulator.py` — main simulator code (using Decimal, dataclass, pure functions for swaps and scenarios).
* `plot_slippage.py` — script to plot slippage vs trade size (requires matplotlib).
* `.gitignore` — ignores unnecessary files (venv, pycache, etc.).
* `requirements.txt` — project dependencies (matplotlib).
* A small example of scenarios inside `dex_simulator.py` (can be run as a script).

---

## Simple Explanation

* **Liquidity pool** — just two "wallets" inside a smart contract holding token A and token B balances (reserve_a, reserve_b).
* **Price (current)** = reserve_b / reserve_a (how much B per unit of A, or vice versa).
* **Invariant**: reserve_a * reserve_b = k (constant, which does not decrease due to fees — actually slightly increases as fees are added to the pool).
* When someone performs a **swap** (gives amount_in of token A), the pool returns amount_out of token B according to the formula (fee included). The reserves change, and the price shifts — this is the price impact / slippage.
* **Additionally**: The simulator includes splitting a trade into parts (`simulate_split_swap`) to demonstrate how consecutive swaps in one pool affect the result (due to the convexity of the AMM curve — slightly worse than a single large swap).

---

## Formulas (used in code)

* amount_in_with_fee = amount_in * (1 - fee)
* amount_out = (reserve_out * amount_in_with_fee) / (reserve_in + amount_in_with_fee)
  (this formula is standard from Uniswap v2 implementation)
* effective_price = amount_out / amount_in
* initial_price = reserve_out / reserve_in
* slippage (%) = (initial_price - effective_price) / initial_price * 100
* price_after = new_reserve_out / new_reserve_in
* price_impact (%) = (initial_price - price_after) / initial_price * 100
* invariant k_before = reserve_in * reserve_out; k_after = new_reserve_in * new_reserve_out (to check that k does not decrease)

---

## Scenario Results

Here is a table with results for three scenarios (small, medium, large swap) for a pool with reserve_a=1000, reserve_b=1000, fee=0.003. Numbers are from the simulation (rounded for readability; full output in console).

| Scenario     | amountIn | amountOut | effectivePrice | slippage% | priceImpact% | newReserveA | newReserveB | kBefore | kAfter     |
| ------------ | -------- | --------- | -------------- | --------- | ------------ | ----------- | ----------- | ------- | ---------- |
| Small (1%)   | 10       | 9.8716    | 0.9872         | 1.2842    | 1.9675       | 1010        | 990.1284    | 1000000 | 1000029.70 |
| Medium (10%) | 100      | 90.6611   | 0.9066         | 9.3389    | 17.3328      | 1100        | 909.3389    | 1000000 | 1000272.80 |
| Large (40%)  | 400      | 285.1015  | 0.7128         | 28.7246   | 48.9358      | 1400        | 714.8985    | 1000000 | 1000857.88 |

Example for splitting a large trade (amountIn 400 split into 10 parts):

* total amountOut: 285.0050
* final reserveA: 1400
* final reserveB: 714.9950

(Full precise values are in console output.)

---

## Slippage Observations

* Slippage is minimal for small trades (1–2%), but grows exponentially for large trades (up to 30%+), due to price shift in the constant-product formula — the chart in `plot_slippage.py` visually shows the parabolic growth.
* Price impact is always higher than slippage, as it reflects the pool's final price change after the swap (full effect), while slippage focuses on the effective price for the trader.
* Splitting a trade into consecutive parts in the same pool gives a slightly worse result (less amountOut) due to the convexity of the AMM curve; in real DeFi, TWAP (over time) or routing through multiple pools/aggregators is used to reduce slippage.

---

## How to Run (Locally, Quickly)

1. **Clone the repo** (if on GitHub): `git clone <repo-url>`
2. **Create and activate a venv**:

   ```
   python -m venv .venv
   source .venv/bin/activate  # Linux / macOS
   .\.venv\Scripts\activate   # Windows
   ```
3. **Install dependencies**:

   ```
   pip install matplotlib  # for chart; Decimal and others are built-in
   ```
4. **Run the simulator**:

   ```
   python dex_simulator.py  # runs scenarios and prints results (amountOut, slippage, etc.)
   ```
5. **Run the chart**:

   ```
   python plot_slippage.py  # plots slippage vs trade size (opens matplotlib window)
   ```

Requirements: Python 3.8+, console access. Expected output: scenario table in console + chart to visualize slippage behavior.

---

## Research Sources

* [Uniswap App](https://app.uniswap.org/) — official Uniswap interface to see pools and swaps in real-time.
* [Uniswap V2 Whitepaper](https://app.uniswap.org/whitepaper.pdf) — official PDF describing constant-product AMM and formula x·y=k.
* [Web Archive](https://web.archive.org/) — internet archive for accessing old versions of articles and documentation.

---