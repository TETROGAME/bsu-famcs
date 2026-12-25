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


# 1. Матрица Холецкого (алгоритм из Задания 1) считается один раз
t_grid = np.arange(n)
Sigma = R_theo(t_grid[:, None] - t_grid[None, :])
L = np.linalg.cholesky(Sigma)

# Генерируем m = 100 независимых реализаций длиной n = 150
Z = np.random.normal(0, 1, size=(n, m))
X_all = mu + (L @ Z).T  # форма (m, n)

# 2. Вычисляем R_tilde_k(h) для каждой из 100 реализаций
R_tilde = np.zeros((m, n))
for k in range(m):
    xk = X_all[k]
    xk_centered = xk - np.mean(xk)
    for h in range(n):
        R_tilde[k, h] = np.sum(xk_centered[h:] * xk_centered[: n - h]) / (n - h)

# 3. Осреднение по ансамблю
R_bar = np.mean(R_tilde, axis=0)

# 4. Выборочное исправленное стандартное отклонение s_R(h)
s_R = np.std(R_tilde, axis=0, ddof=1)

# 5. Стандартная ошибка SE(h)
SE = s_R / np.sqrt(m)

# 6. Границы 95%-го доверительного интервала
ci_low = R_bar - 1.96 * SE
ci_high = R_bar + 1.96 * SE

# 7. Таблица результатов для h = 0, ..., 30
lags = np.arange(max_lag + 1)
theo_vals = R_theo(lags)

print(
    f"{'h':>3} {'R_th':>10} {'R_bar':>10} {'s_R':>10} {'SE':>10} "
    f"{'Нижн. ДИ':>10} {'Верхн. ДИ':>10}"
)
print("-" * 69)
for h in lags:
    print(
        f"{h:>3} {theo_vals[h]:>10.4f} {R_bar[h]:>10.4f} {s_R[h]:>10.4f} "
        f"{SE[h]:>10.4f} {ci_low[h]:>10.4f} {ci_high[h]:>10.4f}"
    )

# 8. Совмещённый график для h = 0, ..., 30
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
plt.plot(lags, ci_low[: max_lag + 1], "b:", lw=1)
plt.plot(lags, ci_high[: max_lag + 1], "b:", lw=1)
plt.axhline(0, color="k", lw=0.8)
plt.xlabel("лаг h")
plt.ylabel("R(h)")
plt.title(f"Осреднённая оценка КФ по m = {m} реализациям (вариант 10)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_task2_ensemble_cov.png", dpi=150)
plt.close()

# 9. Сводные показатели для вывода в отчёт
in_ci = (theo_vals >= ci_low[: max_lag + 1]) & (theo_vals <= ci_high[: max_lag + 1])
rel_err_0 = abs(R_bar[0] - D) / D * 100

print("\nСводка для вывода (Задание 2):")
print(
    f"  R(0) теор. = {D:.4f}, R̄(0) = {R_bar[0]:.4f} ± {1.96 * SE[0]:.4f} "
    f"(отн. погрешность: {rel_err_0:.2f}%)"
)
print(
    f"  max |R̄(h) - R(h)| на h = 0..{max_lag}: "
    f"{np.max(np.abs(R_bar[: max_lag + 1] - theo_vals)):.4f}"
)
print(f"  s_R(0) = {s_R[0]:.4f}, s_R({max_lag}) = {s_R[max_lag]:.4f}")
print(f"  Теоретическая R(h) попала в 95% ДИ для {np.sum(in_ci)} из {len(lags)} лагов")
