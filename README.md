# DEX Simulator — Constant-Product AMM

## Краткое описание
Это небольшой проект-симулятор constant-product AMM (формула x * y = k) — то, что лежит в основе таких DEX как [Uniswap](https://uniswap.org). Цель — показать, как считаются свопы, учитывать fee, и как растёт slippage при увеличении размера сделки. В проекте есть два Python-файла: `dex_simulator.py` (основной симулятор) и `plot_slippage.py` (график slippage). Симулятор использует Decimal для точности расчётов и демонстрирует сценарии с разными размерами трейдов, включая разделение большого свопа на части.

---

## Что в репо
- `dex_simulator.py` — основной код симулятора (с использованием Decimal, dataclass, чистых функций для свопов и сценариев).
- `plot_slippage.py` — скрипт для построения графика slippage vs trade size (требует matplotlib).
- `.gitignore` — игнорирование ненужных файлов (venv, pycache и т.д.).
- `requirements.txt` — зависимости проекта (matplotlib).
- Небольшой пример сценариев внутри `dex_simulator.py` (запускается как скрипт).

---

## Короткое объяснение простыми словами
- **Liquidity pool** — это просто два "кошелька" внутри смарт-контракта с балансами токена A и токена B (reserve_a, reserve_b).
- **Price (текущая)** = reserve_b / reserve_a (сколько B за единицу A, или наоборот).
- **Invariant**: reserve_a * reserve_b = k (константа, которая не уменьшается из-за fee — на самом деле слегка растёт, т.к. fee добавляется в пул).
- Когда кто-то делает **swap** (отдаёт amount_in токена A), пул возвращает amount_out токена B согласно формуле (с учётом fee). Из-за этого резервы меняются, цена сдвигается — это и есть price impact / slippage.
- **Дополнительно**: Симулятор включает разделение трейда на части (simulate_split_swap) для демонстрации, как последовательные свопы в одном пуле влияют на результат (из-за convexity кривой — результат чуть хуже, чем в одном большом свопе).

---

## Формулы (те, что используются в коде)
- amount_in_with_fee = amount_in * (1 - fee)
- amount_out = (reserve_out * amount_in_with_fee) / (reserve_in + amount_in_with_fee)  
  (эта формула — стандартная из реализации Uniswap v2)
- effective_price = amount_out / amount_in
- initial_price = reserve_out / reserve_in
- slippage (%) = (initial_price - effective_price) / initial_price * 100
- price_after = new_reserve_out / new_reserve_in
- price_impact (%) = (initial_price - price_after) / initial_price * 100
- invariant k_before = reserve_in * reserve_out; k_after = new_reserve_in * new_reserve_out (для проверки, что k не уменьшается)

---

## Результаты сценариев
Вот таблица с результатами трёх сценариев (маленький, средний, большой своп) для пула с reserve_a=1000, reserve_b=1000, fee=0.003. Числа получены из симуляции (округлены для читаемости; полный вывод в консоли при запуске).

| Scenario       | amountIn | amountOut | effectivePrice | slippage% | priceImpact% | newReserveA | newReserveB | kBefore | kAfter     |
|----------------|----------|-----------|----------------|-----------|--------------|-------------|-------------|---------|------------|
| Small (1%)    | 10      | 9.8716   | 0.9872        | 1.2842   | 1.9675      | 1010       | 990.1284   | 1000000 | 1000029.70 |
| Medium (10%)  | 100     | 90.6611  | 0.9066        | 9.3389   | 17.3328     | 1100       | 909.3389   | 1000000 | 1000272.80 |
| Large (40%)   | 400     | 285.1015 | 0.7128        | 28.7246  | 48.9358     | 1400       | 714.8985   | 1000000 | 1000857.88 |

Для примера разделения большого трейда (400 amountIn на 10 частей):  
- total amountOut: 285.0050  
- final reserveA: 1400  
- final reserveB: 714.9950  

(Полные точные значения — в выводе консоли.)

---

## Выводы о slippage
- Slippage минимален для маленьких трейдов (1–2%), но экспоненциально растёт для больших (до 30%+), из-за сдвига цены в constant-product формуле — график в `plot_slippage.py` визуально показывает параболический рост.
- Price impact всегда выше slippage, т.к. отражает финальное изменение цены пула после свопа (учитывает полный эффект), в то время как slippage фокусируется на effective price для трейдера.
- Разделение трейда на последовательные части в одном пуле даёт чуть худший результат (меньше amountOut), из-за convexity кривой AMM; для реального снижения slippage в DeFi используют TWAP (over time) или routing через multiple pools/aggregators.

---

## Как запустить (локально, быстро)
1. **Клонируйте репо** (если на GitHub): `git clone <repo-url>`.
2. **Создайте и активируйте venv**:
   ```
   python -m venv .venv
   source .venv/bin/activate  # Linux / macOS
   .\.venv\Scripts\activate   # Windows
   ```
3. **Установите зависимости**:
   ```
   pip install matplotlib  # Для графика; Decimal и другие — built-in
   ```
4. **Запустите симулятор**:
   ```
   python dex_simulator.py  # Запустит сценарии и выведет результаты в консоль (amountOut, slippage и т.д.)
   ```
5. **Запустите график**:
   ```
   python plot_slippage.py  # Построит график slippage vs trade size (откроется в окне matplotlib)
   ```
Требования: Python 3.8+, доступ к консоли. Ожидаемый вывод: Таблица сценариев в консоли + график для визуализации поведения slippage.

---

## Источники research
- [Uniswap App](https://app.uniswap.org/) — официальный интерфейс Uniswap, чтобы видеть пул и свопы в реальном времени.
- [Uniswap V2 Whitepaper](https://app.uniswap.org/whitepaper.pdf) — официальный PDF-документ с описанием constant-product AMM и формулы x·y=k.
- [Web Archive](https://web.archive.org/) — архив интернета для доступа к старым версиям статей и документации.

