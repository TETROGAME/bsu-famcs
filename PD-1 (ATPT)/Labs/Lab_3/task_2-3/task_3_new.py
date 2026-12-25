import matplotlib.pyplot as plt
import numpy as np

np.random.seed(20)


def simulate_random_walk(n_steps, delta, p_plus, p_minus, m_paths=1):
    """
    Моделирование m_paths траекторий случайного блуждания по п. 3.4 и п. 1.3.
    Возвращает массив формы (m_paths, n_steps + 1), где столбец 0 — это xi_0 = 0.
    """
    p_zero = 1.0 - p_plus - p_minus
    assert p_plus > 0 and p_minus > 0 and p_zero >= -1e-12

    # Моделирование ДСВ eta_t методом обратного преобразования (п. 1.3)
    u = np.random.uniform(0.0, 1.0, size=(m_paths, n_steps))
    eta = np.zeros_like(u)
    eta[u < p_minus] = -delta
    eta[u >= p_minus + p_zero] = delta

    # xi_{t + Delta} = xi_t + eta_t, xi_0 = 0
    xi = np.zeros((m_paths, n_steps + 1))
    xi[:, 1:] = np.cumsum(eta, axis=1)
    return xi


def sample_cov(x, h):
    """Выборочная ковариационная функция (как в Заданиях 1–2)."""
    n_ = len(x)
    mu = np.mean(x)
    if h == 0:
        return np.sum((x - mu) ** 2) / n_
    return np.sum((x[h:] - mu) * (x[:-h] - mu)) / (n_ - h)


# Параметры моделирования (предел при Delta -> 0 — стандартный винеровский процесс)
T = 1.0
Delta_small = 0.001
n_w = int(T / Delta_small)
t_w = np.linspace(0, T, n_w + 1)

a, b = 0.0, 1.0
delta_w = b * np.sqrt(Delta_small)
p_plus_w = 0.5 + (a / (2 * b)) * np.sqrt(Delta_small)
p_minus_w = 0.5 - (a / (2 * b)) * np.sqrt(Delta_small)
p_zero_w = 1.0 - p_plus_w - p_minus_w

print(f"Параметры: Delta = {Delta_small}, b = {b}, a = {a}, N = {n_w}, T = {T}")
print(
    f"delta = {delta_w:.6f}, p+ = {p_plus_w:.6f}, p- = {p_minus_w:.6f}, p0 = {p_zero_w:.6f}"
)

m_ens = 500
W_all = simulate_random_walk(n_w, delta_w, p_plus_w, p_minus_w, m_paths=m_ens)

bound = 1.96 * np.sqrt(b**2 * t_w)

plt.figure(figsize=(10, 4.5))
for k in range(5):
    plt.step(
        t_w, W_all[k], where="post", lw=1.0, alpha=0.85, label=f"Траектория {k + 1}"
    )
plt.plot(t_w, bound, "k--", lw=1.2, label="$\\pm 1.96\\sqrt{b^2 t}$")
plt.plot(t_w, -bound, "k--", lw=1.2)
plt.fill_between(t_w, -bound, bound, color="gray", alpha=0.15)
plt.axhline(0, color="k", lw=0.7)
plt.title(
    f"Траектории случайного блуждания $\\xi_t$ (п. 3.4, $\\Delta={Delta_small}, b={b}, a={a}$)"
)
plt.xlabel("t")
plt.ylabel("$\\xi_t$")
plt.legend(loc="upper left", fontsize=8, ncol=2)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_task3_wiener.png", dpi=150)
plt.close()

# Проверка асимптотических свойств E[xi_t] -> a*t и Var[xi_t] -> b^2*t
print(f"\nПроверка асимптотики по ансамблю из {m_ens} траекторий:")
print(f"{'t':>6} {'a*t':>10} {'E_emp':>10} {'b^2*t':>10} {'Var_emp':>10}")
print("-" * 50)
for t_check in [0.1, 0.25, 0.5, 0.75, 1.0]:
    idx = int(round(t_check / Delta_small))
    mean_emp = np.mean(W_all[:, idx])
    var_emp = np.var(W_all[:, idx], ddof=1)
    print(
        f"{t_check:>6.2f} {a * t_check:>10.4f} {mean_emp:>10.4f} "
        f"{b**2 * t_check:>10.4f} {var_emp:>10.4f}"
    )

# Демонстрация нестационарности: выборочная КФ одной траектории
print("\nВыборочная КФ одной траектории (демонстрация нестационарности):")
for h in [0, 1, 2, 5, 10, 20, 50]:
    print(f"  R_hat({h:>2}) = {sample_cov(W_all[0], h):>10.4f}")
