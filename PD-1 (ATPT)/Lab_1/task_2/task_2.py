"""
Лабораторная работа №1. ЗАДАНИЕ 2.
Курс: "Дополнительные главы теории вероятностей"
Тема: Смесь гауссовских распределений (модель засорения Тьюки-Хьюбера).

МОДЕЛЬ:
    СВ xi имеет распределение — смесь двух нормальных законов:

        xi ~ (1 - eps) * N(mu1, sigma1^2)  +  eps * N(mu2, sigma2^2)

    Смысл: с вероятностью (1 - eps) наблюдение приходит из "основного"
    ("чистого") распределения N(mu1, sigma1^2), а с вероятностью eps —
    из "засоряющего" (аномального) распределения N(mu2, sigma2^2).
    Это классическая модель засорения Тьюки-Хьюбера.

СТРУКТУРА ФАЙЛА: код разбит на функции по смыслу (моделирование, статистики,
критерии, графики, вывод), вся последовательность действий собрана в main().

КАК ПОЛЬЗОВАТЬСЯ:
    Впишите номер своего варианта в переменную VARIANT ниже — остальные
    параметры (mu1, mu2, sigma1^2, sigma2^2, eps, n) подставятся из
    таблицы вариантов автоматически.
"""

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

# =============================================================================
# 0. ТАБЛИЦА ВАРИАНТОВ и ПАРАМЕТРЫ
# =============================================================================
# Формат записи:  номер варианта -> (mu1, mu2, sigma1^2, sigma2^2, eps, n)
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
# УТИЛИТА: красивый табличный вывод средствами самого Python (без pandas/
# tabulate) — вычисляем ширину каждого столбца и выравниваем через ljust().
# =============================================================================
def print_table(headers, rows, title=None):
    """headers и элементы rows — уже готовые строки (числа форматируйте
    через f"{x:.4f}" до вызова, чтобы контролировать число знаков)."""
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
# 1. МОДЕЛИРОВАНИЕ СМЕСИ  (пункт 1 задания)
# =============================================================================
def simulate_mixture(mu1, sigma1, mu2, sigma2, eps, n, seed):
    """
    Моделирует n реализаций смеси (1-eps)*N(mu1,sigma1^2) + eps*N(mu2,sigma2^2).

    Смоделировать смесь нельзя одним вызовом rng.normal(...) с
    "усреднёнными" параметрами — это была бы уже другая (обычная
    нормальная) СВ. Правильный способ — двухшаговая процедура, напрямую
    следующая из определения смеси:
      Шаг 1: для каждого из n наблюдений разыгрываем БЕРНУЛЛИЕВСКУЮ (0/1)
             величину: "пришло ли наблюдение из засоряющей компоненты?" —
             с вероятностью eps да, иначе нет.
      Шаг 2: генерируем значение из ТОЙ компоненты, которая "выпала".

    Возвращает (sample, is_contaminated) — саму выборку и булеву маску
    происхождения каждой точки (пригодится для графика и статистики).
    """
    rng = np.random.default_rng(seed)
    is_contaminated = rng.random(n) < eps
    values_from_main = rng.normal(loc=mu1, scale=sigma1, size=n)
    values_from_contam = rng.normal(loc=mu2, scale=sigma2, size=n)
    sample = np.where(is_contaminated, values_from_contam, values_from_main)
    return sample, is_contaminated


def theoretical_mixture_moments(mu1, sigma1_sq, mu2, sigma2_sq, eps):
    """
    Теоретические E[xi] и Var[xi] смеси — считаются по формуле полного
    мат. ожидания и закону полной дисперсии (а НЕ как простое среднее
    параметров компонент!):
        E[xi]   = (1-eps)*mu1 + eps*mu2
        E[xi^2] = (1-eps)*(sigma1^2 + mu1^2) + eps*(sigma2^2 + mu2^2)
        Var[xi] = E[xi^2] - (E[xi])^2
    """
    mean = (1 - eps) * mu1 + eps * mu2
    second_moment = (1 - eps) * (sigma1_sq + mu1**2) + eps * (sigma2_sq + mu2**2)
    variance = second_moment - mean**2
    return mean, variance


# =============================================================================
# 2. ОПИСАТЕЛЬНЫЕ СТАТИСТИКИ  (пункт 4 задания)
# =============================================================================
def describe(x):
    """См. подробные пояснения к выбору формул в файле задания 1 — здесь
    используются ровно те же определения статистик."""
    return {
        "n (число наблюдений)": len(x),
        "среднее": np.mean(x),
        "дисперсия (несмещ.)": np.var(x, ddof=1),
        "стандартное отклонение": np.std(x, ddof=1),
        "минимум": np.min(x),
        "максимум": np.max(x),
        "асимметрия (skewness)": stats.skew(x),
        "эксцесс (excess kurtosis)": stats.kurtosis(x, fisher=True),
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
# 3. ПРОВЕРКА СОГЛАСИЯ С НОРМАЛЬНЫМ ЗАКОНОМ  (пункт 2 задания)
# =============================================================================
def ks_normality_test(sample, mu, sigma):
    """
    Критерий Колмогорова-Смирнова — см. подробное пояснение идеи в файле
    задания 1. Стандартизуем сами (x-mu)/sigma вместо args=(mu, sigma) в
    kstest("norm", ...), чтобы не зависеть от версии scipy.
    """
    standardized = (sample - mu) / sigma
    return stats.kstest(standardized, "norm")


def chi_square_normality_test(x, mu, sigma, n_estimated_params):
    """Критерий хи-квадрат Пирсона — см. подробное пояснение идеи и
    формул в файле задания 1."""
    n = len(x)
    k = max(2, int(np.ceil(1 + 3.322 * np.log10(n))))  # правило Стерджеса

    quantile_levels = np.linspace(0, 1, k + 1)
    edges = stats.norm.ppf(quantile_levels, loc=mu, scale=sigma)
    edges[0], edges[-1] = -np.inf, np.inf

    observed, _ = np.histogram(x, bins=edges)
    expected = np.full(k, n / k)

    df = k - 1 - n_estimated_params
    chi2_res = stats.chisquare(f_obs=observed, f_exp=expected, ddof=n_estimated_params)
    return {
        "k": k,
        "df": df,
        "expected": expected,
        "chi2": chi2_res.statistic,
        "p_value": chi2_res.pvalue,
    }


# =============================================================================
# 4. ГРАФИЧЕСКИЙ АНАЛИЗ  (пункт 3 задания)
# =============================================================================
def plot_diagnostics(
    sample, mu1, sigma1, mu2, sigma2, eps, mu_hat, sigma_hat, filename
):
    """
    Гистограмма выборки + подогнанная нормальная плотность (то, с чем
    сравнивают критерии) + истинная плотность смеси (то, из чего данные
    реально сгенерированы) — разница между ними показывает, насколько
    смесь "маскируется" под нормальный закон.
    """
    fig, ax = plt.subplots(figsize=(7, 5))
    x_grid = np.linspace(sample.min() - 1, sample.max() + 1, 400)
    fitted_normal_pdf = stats.norm.pdf(x_grid, mu_hat, sigma_hat)
    true_mixture_pdf = (1 - eps) * stats.norm.pdf(
        x_grid, mu1, sigma1
    ) + eps * stats.norm.pdf(x_grid, mu2, sigma2)

    ax.hist(
        sample,
        bins=max(5, int(np.sqrt(len(sample)))),
        density=True,
        alpha=0.5,
        color="steelblue",
        edgecolor="white",
        label="Гистограмма выборки",
    )
    ax.plot(
        x_grid,
        fitted_normal_pdf,
        "r-",
        lw=2,
        label=f"Подогнанная N({mu_hat:.2f}, {sigma_hat**2:.2f})",
    )
    ax.plot(x_grid, true_mixture_pdf, "g--", lw=2, label="Истинная плотность смеси")
    ax.set_title("Гистограмма и теоретические плотности")
    ax.set_xlabel("x")
    ax.set_ylabel("плотность")
    ax.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    print(f"\nГрафик сохранён в файл {filename}")
    # См. пояснение в файле задания 1 про интерактивный бэкенд (на Arch:
    # sudo pacman -S tk). Без него — просто безобидное предупреждение,
    # PNG-файл уже сохранён строкой выше.
    plt.show()


# =============================================================================
# MAIN — единая точка входа, связывающая все шаги в нужном порядке
# =============================================================================
def main():
    mu1, mu2, sigma1_sq, sigma2_sq, eps, n = VARIANTS_TABLE[VARIANT]
    sigma1, sigma2 = np.sqrt(sigma1_sq), np.sqrt(sigma2_sq)

    print(
        f"Вариант {VARIANT}: mu1={mu1}, mu2={mu2}, sigma1^2={sigma1_sq}, "
        f"sigma2^2={sigma2_sq}, eps={eps}, n={n}"
    )

    # --- 1. Моделирование ----------------------------------------------------
    sample, is_contaminated = simulate_mixture(
        mu1, sigma1, mu2, sigma2, eps, n, RANDOM_SEED
    )
    n_contam = int(is_contaminated.sum())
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
    # Смесь двух нормальных законов (при mu1 != mu2 или sigma1 != sigma2)
    # сама, СТРОГО ГОВОРЯ, НЕ является нормальным законом. Но при малом eps
    # или близких параметрах компонент отклонение может быть статистически
    # незаметно. Т.к. "одного истинного нормального закона" тут нет (сама
    # модель — не нормальная), тестируем данные против НАИЛУЧШЕГО
    # нормального приближения N(mu_hat, sigma_hat^2), оценённого по выборке
    # — именно так это и делается на практике с реальными данными.
    ks_stat, ks_p = ks_normality_test(sample, mu_hat, sigma_hat)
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

    res = chi_square_normality_test(sample, mu_hat, sigma_hat, n_estimated_params=2)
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
    if np.any(res["expected"] < 5):
        print(
            f"\nВнимание: при n={n} ожидаемые частоты в интервалах "
            f"E_i={res['expected'][0]:.1f} < 5 — критерий хи-квадрат при "
            f"таком малом объёме выборки менее надёжен (это одно из "
            f"условий его корректной применимости)."
        )

    # --- 4. Графики --------------------------------------------------------------
    plot_diagnostics(
        sample, mu1, sigma1, mu2, sigma2, eps, mu_hat, sigma_hat, "task2_plots.png"
    )


if __name__ == "__main__":
    main()
