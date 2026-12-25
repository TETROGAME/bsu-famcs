import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats

# np.random.seed(30)

# --------------------------- Исходные данные (вариант 10) ---------------------
n = 150
mu = 0.0
D = 4.0
alpha = 0.40
W_MA = 7


def R_theo(t):
    at = alpha * np.abs(t)
    return D * np.exp(-at) * (1 + at - 2 * at**2 + at**3 / 3.0)


# --------------------------- Пункт 1. Моделирование ---------------------------
t_grid = np.arange(n)
Sigma = R_theo(t_grid[:, None] - t_grid[None, :])
# Разложение Σ = L Lᵀ (L — нижняя треугольная матрица), затем X = μ + L Z,
# где Z — вектор независимых стандартных нормальных величин
L = np.linalg.cholesky(Sigma)
X = mu + L @ np.random.normal(0, 1, size=n)
t_index = np.arange(1, n + 1)

err_sigma = np.abs(L @ L.T - Sigma).max()
print("ПУНКТ 1. Проверка алгоритма моделирования")
print(f"  max |L Lᵀ - Sigma| = {err_sigma:.3e}")

# --------------------------- Пункт 2. График отсчетов -------------------------
plt.figure(figsize=(10, 3.5))
plt.plot(t_index, X, color="blue", lw=1.2)
plt.title("Реализация X(t), вариант 10")
plt.xlabel("t")
plt.ylabel("X(t)")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig1_realization.png", dpi=150)
plt.close()

# --------------------------- Пункт 3. Статистический анализ -------------------
q25, q50, q75 = np.percentile(X, [25, 50, 75])
iqr = q75 - q25
mean_x, var_x = np.mean(X), np.var(X, ddof=1)
std_x = np.sqrt(var_x)
skew_x, kurt_x = stats.skew(X), stats.kurtosis(X)

print("\nПУНКТ 3а. Описательные статистики")
print(f"  Число наблюдений : {n}")
for name, val in [
    ("Среднее", mean_x),
    ("Медиана", q50),
    ("Дисперсия", var_x),
    ("Ст. отклонение", std_x),
    ("Минимум", X.min()),
    ("Максимум", X.max()),
    ("Асимметрия", skew_x),
    ("Эксцесс", kurt_x),
    ("Квартиль Q1", q25),
    ("Квартиль Q3", q75),
    ("IQR", iqr),
]:
    print(f"  {name:<17}: {val:.4f}")

# 3б. Гистограмма (число интервалов по формуле Стёрджесса)
plt.figure(figsize=(7, 4))
plt.hist(X, bins="sturges", density=True, alpha=0.7, edgecolor="k", color="blue")
xs = np.linspace(X.min() - 1, X.max() + 1, 300)
plt.plot(
    xs, stats.norm.pdf(xs, mean_x, std_x), "r-", lw=1.6, label="Подогнанная N(x̄, s²)"
)
plt.plot(
    xs, stats.norm.pdf(xs, mu, np.sqrt(D)), "g--", lw=1.6, label="Теоретическая N(0, D)"
)
plt.xlabel("Значения X(t)")
plt.ylabel("Плотность вероятности")
plt.legend()
plt.title("Гистограмма выборки")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig2_histogram.png", dpi=150)
plt.close()

# 3в. Однородность (без критериев): две половины по 75 отсчетов
half = n // 2
chunks = [X[:half], X[half:]]
names = ["1-я (t = 1..75)", "2-я (t = 76..150)"]
hom = pd.DataFrame(
    {
        "Половина": names,
        "Среднее": [np.mean(c) for c in chunks],
        "Дисперсия": [np.var(c, ddof=1) for c in chunks],
    }
)
print("\nПУНКТ 3в. Анализ однородности")
print(hom.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

# 3г. Выбросы (без критериев): правило Тьюки и правило 3 сигм
lo, hi = q25 - 1.5 * iqr, q75 + 1.5 * iqr
out_tukey = np.where((X < lo) | (X > hi))[0] + 1
out_3s = np.where(np.abs(X - mean_x) > 3 * std_x)[0] + 1
print("\nПУНКТ 3г. Анализ выбросов")
print(f"  Правило Тьюки : [{lo:.4f}; {hi:.4f}], выбросов: {len(out_tukey)}")
print(
    f"  Правило 3 сигм: [{mean_x - 3*std_x:.4f}; {mean_x + 3*std_x:.4f}], выбросов: {len(out_3s)}"
)

# 3д. График «ящик с усами»
plt.figure(figsize=(5, 4))
plt.boxplot(
    X,
    patch_artist=True,
    widths=0.5,
    boxprops=dict(facecolor="blue"),
    medianprops=dict(color="red"),
)
plt.xticks([1], ["Выборка X(t)"])
plt.ylabel("X(t)")
plt.title("График «ящик с усами»")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig3_box_and_whiskers.png", dpi=150)
plt.close()

# 3е. Нормальная вероятностная бумага и критерии согласия
fig, ax = plt.subplots(figsize=(5, 5))
stats.probplot(X, dist="norm", plot=ax)
ax.set_title("Нормальная вероятностная бумага")
ax.set_xlabel("Теоретические квантили")
ax.set_ylabel("Упорядоченные значения выборки")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig4_qq.png", dpi=150)
plt.close()

ks_stat, ks_p = stats.kstest(X, stats.norm(loc=mu, scale=np.sqrt(D)).cdf)
sw_stat, sw_p = stats.shapiro(X)
print("\nПУНКТ 3е. Критерии согласия с нормальным законом")
print(f"  Колмогорова–Смирнова (H0: N(0, D)): D = {ks_stat:.4f}, p-value = {ks_p:.4f}")
print(f"  Шапиро–Уилка                       : W = {sw_stat:.4f}, p-value = {sw_p:.4f}")

# 3ж. Тренд-анализ (визуально): скользящее среднее и линейная регрессия
ma = np.convolve(X, np.ones(W_MA) / W_MA, mode="valid")
t_ma = np.arange(W_MA // 2 + 1, W_MA // 2 + 1 + len(ma))
slope, intercept = np.polyfit(t_index, X, 1)

plt.figure(figsize=(10, 3.5))
plt.plot(t_index, X, color="steelblue", lw=1, alpha=0.7, label="X(t)")
plt.plot(t_ma, ma, "r-", lw=2, label=f"скользящее среднее (w = {W_MA})")
plt.plot(t_index, slope * t_index + intercept, "k--", lw=1.5, label="линейный тренд")
plt.axhline(mean_x, color="k", ls=":", lw=1, label="среднее")
plt.xlabel("t")
plt.ylabel("X(t)")
plt.title("Тренд-анализ (визуально)")
plt.legend(loc="upper right", fontsize=8)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig5_trend.png", dpi=150)
plt.close()
print("\nПУНКТ 3ж. Тренд-анализ")
print(f"  Наклон линейного тренда b = {slope:.5f}")

# --------------------------- Пункты 4–5. Оценка КФ ----------------------------
R_hat = np.array(
    [np.sum((X[h:] - mean_x) * (X[: n - h] - mean_x)) / (n - h) for h in range(n)]
)
max_lag = int(2 * n / 3)
lags = np.arange(max_lag + 1)

plt.figure(figsize=(10, 4))
plt.plot(
    np.linspace(0, max_lag, 500),
    R_theo(np.linspace(0, max_lag, 500)),
    "r-",
    lw=2,
    label="теоретическая $R(h)$",
)
plt.plot(lags, R_hat[: max_lag + 1], "b--", lw=1.2, label="оценка $\\overline{R}(h)$")
plt.axhline(0, color="k", lw=0.8)
plt.xlabel("лаг h")
plt.ylabel("R(h)")
plt.title("Ковариационная функция и её оценка (вариант 10)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig6_covariance.png", dpi=150)
plt.close()

print("\nПУНКТЫ 4–5. Оценка ковариационной функции")
print(f"  Теоретическая R(0) = {D:.4f}, оценка R̄(0) = {R_hat[0]:.4f}")
err = np.abs(R_hat[: max_lag + 1] - R_theo(lags))
print(f"  max |R̄(h) - R(h)|, h <= 20       : {err[:21].max():.4f}")
print(f"  max |R̄(h) - R(h)|, 20 < h <= {max_lag} : {err[21:].max():.4f}")
