import matplotlib.pyplot as plt
from decimal import Decimal
from dex_simulator import Pool, simulate_swap

# function to plot slippage curve
def plot_slippage_curve():

    pool = Pool(
        reserve_a=Decimal("1000"),
        reserve_b=Decimal("1000")
    )

    fee = Decimal("0.003")

    trade_sizes = []
    slippages = []

    for amount in range(1, 400):
        # run a swap simulation for each trade size
        result = simulate_swap(
            pool,
            Decimal(amount),
            fee,
            "A2B"
        )
        trade_sizes.append(amount)
        slippages.append(float(result.slippage_pct))

    # plot the slippage vs trade size line
    plt.plot(trade_sizes, slippages)

    plt.xlabel("trade size (token a)")
    plt.ylabel("slippage (%)")
    plt.title("slippage vs trade size in constant product amm")

    plt.show()


if __name__ == "__main__":
    plot_slippage_curve()
