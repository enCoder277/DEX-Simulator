from decimal import Decimal, getcontext
from dataclasses import dataclass
from typing import Literal

getcontext().prec = 28

Direction = Literal["A2B", "B2A"]


@dataclass
class Pool:
    # хранит текущие резервы токенов a и b
    reserve_a: Decimal
    reserve_b: Decimal


@dataclass
class SwapResult:
    # результат свопа с разными расчетами
    amount_out: Decimal
    new_reserve_a: Decimal
    new_reserve_b: Decimal
    effective_price: Decimal
    slippage_pct: Decimal
    price_impact_pct: Decimal
    k_before: Decimal
    k_after: Decimal


# функция для расчета цены в пуле
def price(reserve_in: Decimal, reserve_out: Decimal) -> Decimal:
    # просто делим один резерв на другой
    return reserve_out / reserve_in


# функция для расчета сколько токенов получаем за amount_in
def amount_out(
    reserve_in: Decimal,
    reserve_out: Decimal,
    amount_in: Decimal,
    fee: Decimal
) -> Decimal:
    # считаем сколько получим токенов после учета комиссии
    amount_in_with_fee = amount_in * (Decimal(1) - fee)

    numerator = reserve_out * amount_in_with_fee
    denominator = reserve_in + amount_in_with_fee

    return numerator / denominator


# проверяем что входные данные нормальные
def validate_inputs(reserve_in, reserve_out, amount_in, fee):
    if reserve_in <= 0 or reserve_out <= 0:
        raise ValueError("reserves must be positive")
    if amount_in <= 0:
        raise ValueError("amount_in must be positive")
    if fee < 0 or fee >= 1:
        raise ValueError("fee must be between 0 and 1")


# основной своп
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

    # сохраним k до свопа для проверки инварианта
    k_before = reserve_in * reserve_out

    # текущая цена до свопа
    initial_price = price(reserve_in, reserve_out)

    # сколько получаем токенов
    out = amount_out(reserve_in, reserve_out, amount_in, fee)

    new_reserve_in = reserve_in + amount_in
    new_reserve_out = reserve_out - out

    # k после свопа
    k_after = new_reserve_in * new_reserve_out

    # сколько реально стоит один токен в этой сделке
    effective_price = out / amount_in

    # расчет слippage
    slippage = (initial_price - effective_price) / initial_price * Decimal(100)

    # расчет price impact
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


# функция для разделения большой сделки на несколько маленьких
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
        # делаем маленький своп
        result = simulate_swap(
            current_pool,
            amount_per_trade,
            fee,
            direction
        )
        total_out += result.amount_out
        # обновляем резервы для следующей части
        current_pool = Pool(
            result.new_reserve_a,
            result.new_reserve_b
        )

    return total_out, current_pool


# функция для запуска всех сценариев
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
        # симуляция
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
