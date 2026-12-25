import matplotlib.pyplot as plt
import numpy as np

np.random.seed(20)

# Исходные данные (вариант 10)
n = 150
m = 100
mu = 0.0
D = 4.0
alpha = 0.40
max_lag = 30  # по условию h = 0, ..., 30


def R_theo(t):
    at = alpha * np.abs(t)
    return D * np.exp(-at) * (1 + at - 2 * at**2 + at**3 / 3.0)


# 1. Матрица Холецкого считается один раз
t_grid = np.arange(n)
Sigma = R_theo(t_grid[:, None] - t_grid[None, :])
L = np.linalg.cholesky(Sigma)

# Генерируем сразу m = 100 реализаций длиной n = 150
# Z имеет форму (n, m), после умножения L @ Z получаем (n, m), транспонируем в (m, n)
Z = np.random.normal(0, 1, size=(n, m))
X_all = mu + (L @ Z).T  # форма (100, 150)

# 2. Вычисляем R_tilde_k(h) для каждой из 100 реализаций
R_tilde = np.zeros((m, n))
for k in range(m):
    xk = X_all[k]
    xk_centered = xk - np.mean(xk)
    for h in range(n):
        R_tilde[k, h] = np.sum(xk_centered[h:] * xk_centered[: n - h]) / (n - h)

# 3. Осреднение по ансамблю (по оси 0 — по 100 реализациям)
R_bar = np.mean(R_tilde, axis=0)

# 4. Выборочное исправленное стандартное отклонение s_R(h)
s_R = np.std(R_tilde, axis=0, ddof=1)

# 5. Стандартная ошибка SE(h)
SE = s_R / np.sqrt(m)

# 6. Границы 95%-го доверительного интервала
ci_low = R_bar - 1.96 * SE
ci_high = R_bar + 1.96 * SE

# 7. График для h = 0, ..., 30
lags = np.arange(max_lag + 1)
h_dense = np.linspace(0, max_lag, 400)

plt.figure(figsize=(10, 4.5))
plt.plot(h_dense, R_theo(h_dense), "r-", lw=2, label="Теоретическая $R(h)$")
plt.plot(
    lags,
    R_bar[: max_lag + 1],
    "b--",
    lw=1.5,
    label="Осреднённая оценка $\\overline{R}(h)$",
)
plt.fill_between(
    lags,
    ci_low[: max_lag + 1],
    ci_high[: max_lag + 1],
    color="blue",
    alpha=0.2,
    label="95% доверительный интервал",
)
plt.axhline(0, color="k", lw=0.8)
plt.xlabel("лаг h")
plt.ylabel("R(h)")
plt.title(f"Осреднённая оценка КФ по m = {m} реализациям (вариант 10)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_task2_ensemble_cov.png", dpi=150)
plt.show()

# Полезные числа для вывода в отчёт
theo_vals = R_theo(lags)
in_ci = (theo_vals >= ci_low[: max_lag + 1]) & (theo_vals <= ci_high[: max_lag + 1])
print(
    f"R(0) теоретическая = {D:.4f}, усреднённая R̄(0) = {R_bar[0]:.4f} ± {1.96 * SE[0]:.4f}"
)
print(
    f"max |R̄(h) - R(h)| на h = 0..{max_lag}: {np.max(np.abs(R_bar[: max_lag + 1] - theo_vals)):.4f}"
)
print(f"Теоретическая R(h) попала в 95% ДИ в {np.sum(in_ci)} из {len(lags)} лагов")
