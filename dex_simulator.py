from decimal import Decimal, getcontext
from dataclasses import dataclass
from typing import Literal

getcontext().prec = 28

Direction = Literal["A2B", "B2A"]


@dataclass
class Pool:
    # holds current reserves for token a and token b
    reserve_a: Decimal
    reserve_b: Decimal


@dataclass
class SwapResult:
    # result of a swap, with useful metrics included
    amount_out: Decimal
    new_reserve_a: Decimal
    new_reserve_b: Decimal
    effective_price: Decimal
    slippage_pct: Decimal
    price_impact_pct: Decimal
    k_before: Decimal
    k_after: Decimal


# simple helper: price in the pool (how many reserve_out per 1 reserve_in)
def price(reserve_in: Decimal, reserve_out: Decimal) -> Decimal:
    # just divide reserves to get the current price
    return reserve_out / reserve_in


# compute how many tokens we get for amount_in (fee applied)
def amount_out(
    reserve_in: Decimal,
    reserve_out: Decimal,
    amount_in: Decimal,
    fee: Decimal
) -> Decimal:
    # apply fee and compute output using constant-product formula
    amount_in_with_fee = amount_in * (Decimal(1) - fee)

    numerator = reserve_out * amount_in_with_fee
    denominator = reserve_in + amount_in_with_fee

    return numerator / denominator


# basic input validation to avoid nonsense values
def validate_inputs(reserve_in, reserve_out, amount_in, fee):
    if reserve_in <= 0 or reserve_out <= 0:
        raise ValueError("reserves must be positive")
    if amount_in <= 0:
        raise ValueError("amount_in must be positive")
    if fee < 0 or fee >= 1:
        raise ValueError("fee must be between 0 and 1")


# main swap simulation function
def simulate_swap(
    pool: Pool,
    amount_in: Decimal,
    fee: Decimal,
    direction: Direction
) -> SwapResult:

    if direction == "A2B":
        reserve_in = pool.reserve_a
        reserve_out = pool.reserve_b
    else:
        reserve_in = pool.reserve_b
        reserve_out = pool.reserve_a

    validate_inputs(reserve_in, reserve_out, amount_in, fee)

    # save k before swap to check invariant later
    k_before = reserve_in * reserve_out

    # current price before the swap
    initial_price = price(reserve_in, reserve_out)

    # calculate how much out we recieve (after fee)
    out = amount_out(reserve_in, reserve_out, amount_in, fee)

    new_reserve_in = reserve_in + amount_in
    new_reserve_out = reserve_out - out

    # compute k after swap
    k_after = new_reserve_in * new_reserve_out

    # effective price for this trade (what user actually got)
    effective_price = out / amount_in

    # slippage = difference between expected price and effective price
    slippage = (initial_price - effective_price) / initial_price * Decimal(100)

    # price impact = how much the pool price moved after the trade
    price_after = price(new_reserve_in, new_reserve_out)
    price_impact = (initial_price - price_after) / initial_price * Decimal(100)

    if direction == "A2B":
        new_a = new_reserve_in
        new_b = new_reserve_out
    else:
        new_a = new_reserve_out
        new_b = new_reserve_in

    return SwapResult(
        amount_out=out,
        new_reserve_a=new_a,
        new_reserve_b=new_b,
        effective_price=effective_price,
        slippage_pct=slippage,
        price_impact_pct=price_impact,
        k_before=k_before,
        k_after=k_after
    )


# split a large trade into multiple smaller trades (simple approach)
def simulate_split_swap(
    pool: Pool,
    total_amount: Decimal,
    fee: Decimal,
    direction: Direction,
    parts: int
):

    amount_per_trade = total_amount / Decimal(parts)

    current_pool = Pool(pool.reserve_a, pool.reserve_b)

    total_out = Decimal(0)

    for _ in range(parts):
        # perform a small swap part
        result = simulate_swap(
            current_pool,
            amount_per_trade,
            fee,
            direction
        )
        total_out += result.amount_out
        # update pool reserves for next iteration
        current_pool = Pool(
            result.new_reserve_a,
            result.new_reserve_b
        )

    return total_out, current_pool


# run example scenarios and print readable output
def run_scenarios():

    pool = Pool(
        reserve_a=Decimal("1000"),
        reserve_b=Decimal("1000")
    )

    fee = Decimal("0.003")

    scenarios = [
        ("small swap (1%)", Decimal("10")),
        ("medium swap (10%)", Decimal("100")),
        ("large swap (40%)", Decimal("400"))
    ]

    print("\nconstant product amm simulation\n")

    for name, amount in scenarios:
        # simulate
        result = simulate_swap(pool, amount, fee, "A2B")

        print(name)
        print("amountIn:", amount)
        print("amountOut:", result.amount_out)
        print("effective price:", result.effective_price)
        print("slippage %:", result.slippage_pct)
        print("price impact %:", result.price_impact_pct)
        print("new reserveA:", result.new_reserve_a)
        print("new reserveB:", result.new_reserve_b)
        print("k before:", result.k_before)
        print("k after :", result.k_after)
        print("-" * 40)

    print("\nsplit swap example\n")

    total_out, new_pool = simulate_split_swap(
        pool,
        Decimal("400"),
        fee,
        "A2B",
        parts=10
    )

    print("large trade split into 10 swaps")
    print("total amountOut:", total_out)
    print("final reserveA:", new_pool.reserve_a)
    print("final reserveB:", new_pool.reserve_b)


if __name__ == "__main__":
    run_scenarios()
