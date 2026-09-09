# -*- coding: utf-8 -*-
"""
Лабораторная работа №1. ЗАДАНИЕ 2. (версия БЕЗ numpy/scipy)
Курс: "Дополнительные главы теории вероятностей"
Тема: Смесь гауссовских распределений (модель засорения Тьюки-Хьюбера).

Как и в task1_pure_python.py — вся генерация и статистика реализована
средствами стандартной библиотеки (`random`, `math`), matplotlib
используется только для отрисовки графиков. Подробные пояснения к
формулам (Бокс-Мюллер, erf, бисекция, ряд Колмогорова, неполная
гамма-функция) — см. комментарии в файле задания 1, здесь они не
повторяются целиком, чтобы не раздувать файл, но лежат в тех же
функциях один в один.

МОДЕЛЬ:
    xi ~ (1 - eps) * N(mu1, sigma1^2)  +  eps * N(mu2, sigma2^2)

КАК ПОЛЬЗОВАТЬСЯ: впишите номер варианта в VARIANT ниже.
"""

import math
import random

import matplotlib.pyplot as plt

# =============================================================================
# 0. ТАБЛИЦА ВАРИАНТОВ и ПАРАМЕТРЫ
# =============================================================================
VARIANTS_TABLE = {
    1: (0, 0, 1, 0.5, 0.05, 20),
    2: (0, 0, 1, 2.0, 0.05, 20),
    3: (0, 0, 1, 4.0, 0.05, 20),
    4: (0, 0, 1, 0.5, 0.25, 20),
    5: (0, 0, 1, 0.5, 0.45, 20),
    6: (0, 0, 1, 0.5, 0.05, 50),
    7: (0, 0, 1, 0.5, 0.05, 100),
    8: (0, 0, 1, 0.5, 0.05, 500),
    9: (0, 0, 1, 2.0, 0.25, 20),
    10: (0, 0, 1, 2.0, 0.45, 20),
    11: (0, 0, 1, 2.0, 0.05, 50),
    12: (0, 0, 1, 2.0, 0.05, 100),
    13: (0, 0, 1, 2.0, 0.05, 500),
    14: (0, 0, 1, 4.0, 0.25, 20),
    15: (0, 0, 1, 4.0, 0.45, 200),
    16: (0, 6, 1, 2.0, 0.45, 100),
    17: (0, 6, 1, 2.0, 0.45, 50),
    18: (0, 6, 1, 1.0, 0.25, 100),
    19: (0, 6, 1, 1.0, 0.05, 500),
    20: (0, 6, 1, 0.5, 0.45, 100),
    21: (0, 6, 1, 0.5, 0.45, 50),
    22: (0, 6, 1, 2.0, 0.05, 20),
    23: (0, 6, 1, 1.0, 0.05, 20),
    24: (0, 6, 1, 0.5, 0.05, 20),
}

VARIANT = 22
ALPHA = 0.05
RANDOM_SEED = 42


# =============================================================================
# УТИЛИТА: красивый табличный вывод
# =============================================================================
def print_table(headers, rows, title=None):
    all_rows = [headers] + rows
    col_widths = [max(len(str(cell)) for cell in col) for col in zip(*all_rows)]

    def border():
        return "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    def format_row(row):
        cells = (str(c).ljust(w) for c, w in zip(row, col_widths))
        return "| " + " | ".join(cells) + " |"

    if title:
        print(title)
    print(border())
    print(format_row(headers))
    print(border())
    for row in rows:
        print(format_row(row))
    print(border())


def verdict(p_value, alpha=ALPHA):
    return "H0 не отвергается" if p_value > alpha else "H0 ОТВЕРГАЕТСЯ"


# =============================================================================
# 1. НОРМАЛЬНОЕ РАСПРЕДЕЛЕНИЕ "С НУЛЯ" (см. подробности в задании 1)
# =============================================================================
def normal_pdf(x, mu, sigma):
    return math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2.0 * math.pi))


def normal_cdf(x, mu, sigma):
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))


def standard_normal_ppf(p):
    """Метод бисекции — подробности см. в задании 1."""
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if normal_cdf(mid, 0.0, 1.0) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def normal_ppf(p, mu, sigma):
    return mu + sigma * standard_normal_ppf(p)


def _standard_normal(rng):
    """Преобразование Бокса-Мюллера — подробности см. в задании 1."""
    u1 = rng.random()
    while u1 <= 1e-300:
        u1 = rng.random()
    u2 = rng.random()
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


# =============================================================================
# 2. МОДЕЛИРОВАНИЕ СМЕСИ  (пункт 1 задания)
# =============================================================================
def simulate_mixture(mu1, sigma1, mu2, sigma2, eps, n, seed):
    """
    Моделирует n реализаций смеси (1-eps)*N(mu1,sigma1^2) + eps*N(mu2,sigma2^2)
    БЕЗ numpy — двухшаговая процедура, напрямую следующая из определения
    смеси (см. подробное объяснение идеи в "большой" версии файла):
      Шаг 1: для каждого наблюдения бросаем "монетку" с вероятностью eps
             (rng.random() < eps) — определяем, из какой компоненты берём.
      Шаг 2: генерируем значение именно из этой компоненты через
             _standard_normal(rng), отмасштабированное под (mu, sigma).

    rng — один и тот же экземпляр random.Random(seed) используется и для
    Бернуллиевских решений, и для самих нормальных величин: так вся
    последовательность случайных чисел воспроизводима по одному seed
    (аналог того, что в "большой" версии делал единый np.random.default_rng).
    """
    rng = random.Random(seed)
    sample = []
    is_contaminated = []
    for _ in range(n):
        contaminated = rng.random() < eps
        is_contaminated.append(contaminated)
        if contaminated:
            sample.append(mu2 + sigma2 * _standard_normal(rng))
        else:
            sample.append(mu1 + sigma1 * _standard_normal(rng))
    return sample, is_contaminated


def theoretical_mixture_moments(mu1, sigma1_sq, mu2, sigma2_sq, eps):
    """E[xi] и Var[xi] смеси — см. вывод формулы в "большой" версии файла."""
    mean = (1 - eps) * mu1 + eps * mu2
    second_moment = (1 - eps) * (sigma1_sq + mu1**2) + eps * (sigma2_sq + mu2**2)
    variance = second_moment - mean**2
    return mean, variance


# =============================================================================
# 3. ОПИСАТЕЛЬНЫЕ СТАТИСТИКИ  (пункт 4 задания)
# =============================================================================
def describe(x):
    """См. подробные пояснения к формулам в задании 1 — используются те же."""
    n = len(x)
    mean = sum(x) / n
    variance = sum((xi - mean) ** 2 for xi in x) / (n - 1)
    std = math.sqrt(variance)
    m2 = sum((xi - mean) ** 2 for xi in x) / n
    m3 = sum((xi - mean) ** 3 for xi in x) / n
    m4 = sum((xi - mean) ** 4 for xi in x) / n
    skewness = m3 / m2**1.5
    kurtosis = m4 / m2**2 - 3.0
    return {
        "n (число наблюдений)": n,
        "среднее": mean,
        "дисперсия (несмещ.)": variance,
        "стандартное отклонение": std,
        "минимум": min(x),
        "максимум": max(x),
        "асимметрия (skewness)": skewness,
        "эксцесс (excess kurtosis)": kurtosis,
    }


def print_descriptive_stats(desc):
    rows = [
        [name, f"{value:.4f}" if isinstance(value, float) else str(value)]
        for name, value in desc.items()
    ]
    print_table(
        ["Статистика", "Значение"], rows, title="\n=== 4. Описательные статистики ==="
    )


# =============================================================================
# 4. КРИТЕРИИ СОГЛАСИЯ С НОРМАЛЬНЫМ ЗАКОНОМ  (пункт 2 задания)
# =============================================================================
def kolmogorov_asymptotic_pvalue(d, n):
    """Асимптотический ряд Колмогорова — подробности см. в задании 1."""
    t = math.sqrt(n) * d
    if t < 0.2:
        return 1.0
    total = 0.0
    for k in range(1, 101):
        term = ((-1) ** (k - 1)) * math.exp(-2.0 * k * k * t * t)
        total += term
        if abs(term) < 1e-12:
            break
    return min(1.0, max(0.0, 2.0 * total))


def ks_test_manual(sample, mu, sigma):
    """Статистика D_n и p-value критерия Колмогорова-Смирнова — см.
    подробное объяснение идеи в задании 1."""
    n = len(sample)
    xs = sorted(sample)
    d_max = 0.0
    for i, x in enumerate(xs, start=1):
        f0 = normal_cdf(x, mu, sigma)
        d_max = max(d_max, i / n - f0, f0 - (i - 1) / n)
    return d_max, kolmogorov_asymptotic_pvalue(d_max, n)


def _lower_incomplete_gamma_series(a, x):
    """Ряд для нижней неполной гамма-функции — см. задание 1."""
    gln = math.lgamma(a)
    ap = a
    total = 1.0 / a
    delta = total
    for _ in range(300):
        ap += 1.0
        delta *= x / ap
        total += delta
        if abs(delta) < abs(total) * 1e-14:
            break
    return total * math.exp(-x + a * math.log(x) - gln)


def _upper_incomplete_gamma_continued_fraction(a, x):
    """Непрерывная дробь для верхней неполной гамма-функции — см. задание 1."""
    gln = math.lgamma(a)
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi_square_survival(x, df):
    """p-value хи-квадрат критерия через неполную гамма-функцию — см. задание 1."""
    a = df / 2.0
    xx = x / 2.0
    if xx <= 0:
        return 1.0
    if xx < a + 1.0:
        return 1.0 - _lower_incomplete_gamma_series(a, xx)
    return _upper_incomplete_gamma_continued_fraction(a, xx)


def chi_square_normality_test_manual(x, mu, sigma, n_estimated_params):
    """Критерий хи-квадрат Пирсона — см. подробности в задании 1."""
    n = len(x)
    k = max(2, math.ceil(1 + 3.322 * math.log10(n)))

    inner_edges = [normal_ppf(i / k, mu, sigma) for i in range(1, k)]
    edges = [-math.inf] + inner_edges + [math.inf]

    observed = [0] * k
    for xi in x:
        for j in range(k):
            if edges[j] <= xi < edges[j + 1]:
                observed[j] += 1
                break
        else:
            observed[-1] += 1

    expected = n / k
    chi2_stat = sum((o - expected) ** 2 / expected for o in observed)
    df = k - 1 - n_estimated_params
    p_value = chi_square_survival(chi2_stat, df)
    return {
        "k": k,
        "df": df,
        "chi2": chi2_stat,
        "p_value": p_value,
        "expected": expected,
    }


# =============================================================================
# 5. ГРАФИЧЕСКИЙ АНАЛИЗ  (пункт 3 задания) — matplotlib только рисует
# =============================================================================
def qq_plot_data(sample, mu, sigma):
    """ "Формула Блома" для позиций на Q-Q графике — см. задание 1."""
    n = len(sample)
    xs = sorted(sample)
    theoretical_q = [standard_normal_ppf((i - 0.5) / n) for i in range(1, n + 1)]
    return theoretical_q, xs


def plot_diagnostics(
    sample,
    is_contaminated,
    mu1,
    sigma1,
    mu2,
    sigma2,
    eps,
    mu_hat,
    sigma_hat,
    seed,
    filename,
):
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    n = len(sample)

    # --- (1) Гистограмма + подогнанная плотность + истинная плотность смеси ---
    lo, hi = min(sample) - 1, max(sample) + 1
    x_grid = [lo + (hi - lo) * i / 399 for i in range(400)]
    fitted_pdf = [normal_pdf(x, mu_hat, sigma_hat) for x in x_grid]
    true_mixture_pdf = [
        (1 - eps) * normal_pdf(x, mu1, sigma1) + eps * normal_pdf(x, mu2, sigma2)
        for x in x_grid
    ]

    bins = max(5, int(math.sqrt(n)))
    axes[0].hist(
        sample,
        bins=bins,
        density=True,
        alpha=0.5,
        color="steelblue",
        edgecolor="white",
        label="Гистограмма выборки",
    )
    axes[0].plot(
        x_grid,
        fitted_pdf,
        "r-",
        lw=2,
        label=f"Подогнанная N({mu_hat:.2f}, {sigma_hat**2:.2f})",
    )
    axes[0].plot(
        x_grid, true_mixture_pdf, "g--", lw=2, label="Истинная плотность смеси"
    )
    axes[0].set_title("Гистограмма и теоретические плотности")
    axes[0].set_xlabel("x")
    axes[0].set_ylabel("плотность")
    axes[0].legend(fontsize=8)

    # --- (2) Происхождение наблюдений ------------------------------------------
    rng = random.Random(seed)
    jitter = [rng.gauss(0, 0.02) for _ in range(n)]  # только для читаемости точек по Y;
    # rng.gauss тут не проблема — это не часть моделируемой выборки, просто
    # косметическое смещение точек на графике, чтобы они не сливались в линию
    main_x = [s for s, c in zip(sample, is_contaminated) if not c]
    main_y = [j for j, c in zip(jitter, is_contaminated) if not c]
    contam_x = [s for s, c in zip(sample, is_contaminated) if c]
    contam_y = [j for j, c in zip(jitter, is_contaminated) if c]
    axes[1].scatter(
        main_x,
        main_y,
        color="steelblue",
        alpha=0.7,
        label=f"Основная N({mu1},{sigma1**2:.0f})",
    )
    axes[1].scatter(
        contam_x,
        contam_y,
        color="crimson",
        alpha=0.7,
        label=f"Засоряющая N({mu2},{sigma2**2:.0f})",
    )
    axes[1].set_title("Происхождение наблюдений")
    axes[1].set_xlabel("x")
    axes[1].set_yticks([])
    axes[1].legend(fontsize=8)

    # --- (3) Q-Q график ----------------------------------------------------------
    theoretical_q, sample_sorted = qq_plot_data(sample, mu_hat, sigma_hat)
    axes[2].scatter(theoretical_q, sample_sorted, s=15, color="steelblue", alpha=0.7)
    ref_x = [min(theoretical_q), max(theoretical_q)]
    ref_y = [mu_hat + sigma_hat * q for q in ref_x]
    axes[2].plot(ref_x, ref_y, "r-", lw=2, label="Линия идеального согласия")
    axes[2].set_title("Q-Q график (сравнение с нормальным распределением)")
    axes[2].legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    print(f"\nГрафик сохранён в файл {filename}")
    plt.show()


# =============================================================================
# MAIN
# =============================================================================
def main():
    mu1, mu2, sigma1_sq, sigma2_sq, eps, n = VARIANTS_TABLE[VARIANT]
    sigma1, sigma2 = math.sqrt(sigma1_sq), math.sqrt(sigma2_sq)

    print(
        f"Вариант {VARIANT}: mu1={mu1}, mu2={mu2}, sigma1^2={sigma1_sq}, "
        f"sigma2^2={sigma2_sq}, eps={eps}, n={n}"
    )
    print("(генерация и статистика — без numpy/scipy, только random+math)")

    # --- 1. Моделирование ----------------------------------------------------
    sample, is_contaminated = simulate_mixture(
        mu1, sigma1, mu2, sigma2, eps, n, RANDOM_SEED
    )
    n_contam = sum(is_contaminated)
    print(
        f"Из {n} наблюдений {n_contam} ({n_contam / n:.1%}) оказались из "
        f"'засоряющей' компоненты N({mu2}, {sigma2_sq}) — "
        f"ожидалось около eps*n = {eps * n:.1f}"
    )

    mean_true, var_true = theoretical_mixture_moments(
        mu1, sigma1_sq, mu2, sigma2_sq, eps
    )
    print(
        f"Теоретические E[xi]={mean_true:.4f}, Var[xi]={var_true:.4f} "
        f"(для сравнения с выборочными значениями ниже)"
    )

    # --- 2. Описательные статистики -------------------------------------------
    desc = describe(sample)
    print_descriptive_stats(desc)
    mu_hat = desc["среднее"]
    sigma_hat = desc["стандартное отклонение"]

    # --- 3. Критерии согласия ---------------------------------------------------
    ks_stat, ks_p = ks_test_manual(sample, mu_hat, sigma_hat)
    print_table(
        ["Критерий", "mu", "sigma", "Статистика", "p-value", "Вывод"],
        [
            [
                "Колмогоров-Смирнов",
                f"{mu_hat:.4f}",
                f"{sigma_hat:.4f}",
                f"{ks_stat:.4f}",
                f"{ks_p:.4f}",
                verdict(ks_p),
            ]
        ],
        title="\n=== 3. Проверка согласия с нормальным законом ===",
    )

    res = chi_square_normality_test_manual(
        sample, mu_hat, sigma_hat, n_estimated_params=2
    )
    print_table(
        ["Критерий", "k", "df", "chi2", "p-value", "Вывод"],
        [
            [
                "Хи-квадрат Пирсона",
                res["k"],
                res["df"],
                f"{res['chi2']:.4f}",
                f"{res['p_value']:.4f}",
                verdict(res["p_value"]),
            ]
        ],
    )
    if res["expected"] < 5:
        print(
            f"\nВнимание: при n={n} ожидаемая частота E_i={res['expected']:.1f} "
            f"< 5 — критерий хи-квадрат при таком малом объёме выборки менее "
            f"надёжен (это одно из условий его корректной применимости)."
        )

    # --- 4. Графики --------------------------------------------------------------
    plot_diagnostics(
        sample,
        is_contaminated,
        mu1,
        sigma1,
        mu2,
        sigma2,
        eps,
        mu_hat,
        sigma_hat,
        RANDOM_SEED,
        "task2_plots_pure_python.png",
    )


if __name__ == "__main__":
    main()
