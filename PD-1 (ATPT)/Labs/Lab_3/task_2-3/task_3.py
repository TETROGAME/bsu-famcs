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

    # Моделирование ДСВ eta_t через БСВ a ~ R[0, 1) (п. 1.3)
    u = np.random.uniform(0.0, 1.0, size=(m_paths, n_steps))
    eta = np.zeros_like(u)
    eta[u < p_minus] = -delta
    eta[u >= p_minus + p_zero] = delta

    # xi_{t + Delta} = xi_t + eta_t, xi_0 = 0
    xi = np.zeros((m_paths, n_steps + 1))
    xi[:, 1:] = np.cumsum(eta, axis=1)
    return xi


# ---------------- Часть 1. Дискретное случайное блуждание ----------------
n_steps = 150
Delta = 1.0
delta = 1.0
t_grid = np.arange(n_steps + 1) * Delta

# Симметричное (p+ = p- = 0.4, p0 = 0.2) и со сносом (p+ = 0.45, p- = 0.35, p0 = 0.2)
rw_sym = simulate_random_walk(n_steps, delta, p_plus=0.40, p_minus=0.40, m_paths=3)
rw_drift = simulate_random_walk(n_steps, delta, p_plus=0.45, p_minus=0.35, m_paths=3)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for k in range(3):
    axes[0].step(t_grid, rw_sym[k], where="post", lw=1.2, label=f"Траектория {k + 1}")
    axes[1].step(t_grid, rw_drift[k], where="post", lw=1.2, label=f"Траектория {k + 1}")

axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_title("Симметричное блуждание ($p_+ = p_- = 0.4, p_0 = 0.2$)")
axes[0].set_xlabel("t")
axes[0].set_ylabel("$\\xi_t$")
axes[0].legend(fontsize=8)
axes[0].grid(alpha=0.3)

axes[1].plot(
    t_grid,
    (0.45 - 0.35) * delta * t_grid,
    "k--",
    lw=1.5,
    label="Теор. среднее $E\\{\\xi_t\\}$",
)
axes[1].set_title("Блуждание со сносом ($p_+ = 0.45, p_- = 0.35, p_0 = 0.2$)")
axes[1].set_xlabel("t")
axes[1].set_ylabel("$\\xi_t$")
axes[1].legend(fontsize=8)
axes[1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig("fig_task3_discrete_rw.png", dpi=150)
plt.close()

# ---------------- Часть 2. Предел при Delta -> 0 (винеровский процесс) ----------------
T = 1.0
Delta_small = 0.001
n_w = int(T / Delta_small)
t_w = np.linspace(0, T, n_w + 1)

# Стандартный винеровский процесс: a = 0, b = 1 => delta = sqrt(Delta), p+ = p- = 0.5
a, b = 0.0, 1.0
delta_w = b * np.sqrt(Delta_small)
p_plus_w = 0.5 + (a / (2 * b)) * np.sqrt(Delta_small)
p_minus_w = 0.5 - (a / (2 * b)) * np.sqrt(Delta_small)

m_ens = 500
W_all = simulate_random_walk(n_w, delta_w, p_plus_w, p_minus_w, m_paths=m_ens)

plt.figure(figsize=(10, 4))
for k in range(5):
    plt.plot(t_w, W_all[k], lw=1.0, alpha=0.8, label=f"Траектория {k + 1}")
plt.plot(t_w, 1.96 * np.sqrt(t_w), "k--", lw=1.2, label="$\\pm 1.96\\sqrt{t}$")
plt.plot(t_w, -1.96 * np.sqrt(t_w), "k--", lw=1.2)
plt.axhline(0, color="k", lw=0.7)
plt.title(
    f"Аппроксимация стандартного винеровского процесса ($a=0, b=1, \\Delta={Delta_small}$)"
)
plt.xlabel("t")
plt.ylabel("$w_t$")
plt.legend(fontsize=8, ncol=2)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_task3_wiener.png", dpi=150)
plt.close()

# Проверка точности аппроксимации в момент t = T = 1 по ансамблю из 500 траекторий
print(f"Винеровский процесс в t = {T} (по {m_ens} траекториям):")
print(f"  Выборочное среднее : {np.mean(W_all[:, -1]):.4f} (теория: {a * T:.4f})")
print(
    f"  Выборочная дисперсия: {np.var(W_all[:, -1], ddof=1):.4f} (теория: {b**2 * T:.4f})"
)
