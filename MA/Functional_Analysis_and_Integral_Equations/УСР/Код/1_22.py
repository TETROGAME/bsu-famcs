import math

import matplotlib.pyplot as plt
import numpy as np


# Исходная функция g(x) = x^4 + 10x^3 - 1
def g(x):
    return x**4 + 10 * x**3 - 1


# Априорная оценка количества итераций
def apriori(x_0, x_1, epsilon, alpha):
    return math.floor(math.log(epsilon * (1 - alpha) / abs(x_0 - x_1), alpha)) + 1


# Апостериорная оценка погрешности
def aposteriori(x_n, x_n1, alpha):
    return alpha / (1 - alpha) * abs(x_n - x_n1)


# Метод последовательных приближений
def msa(f_func, x_0, alpha, epsilon):
    iterations = 0
    x_prev = x_0
    x_curr = f_func(x_prev)
    while True:
        iterations += 1
        if aposteriori(x_curr, x_prev, alpha) <= epsilon:
            break
        x_prev = x_curr
        x_curr = f_func(x_prev)
    return x_curr, iterations


epsilon = 1e-4

# ---------------------------------------------------------
# 1. Нахождение положительного корня на отрезке [0.4, 0.5]
# ---------------------------------------------------------
k1_pos, k2_pos = 5.056, 8.0
lam_pos = 2.0 / (k1_pos + k2_pos)
alpha_pos = (k2_pos - k1_pos) / (k2_pos + k1_pos)

f_pos = lambda x: x - lam_pos * g(x)
x0_pos = 0.5

n_apr_pos = apriori(x0_pos, f_pos(x0_pos), epsilon, alpha_pos)
sol_pos, iter_pos = msa(f_pos, x0_pos, alpha_pos, epsilon)

print("=== Положительный корень (отрезок [0.4, 0.5]) ===")
print(f"Параметр lambda: {lam_pos:.8f}")
print(f"Коэффициент сжатия alpha: {alpha_pos:.8f}")
print(f"apriori number of iterations: {n_apr_pos}")
print(f"aposteriori number of iterations: {iter_pos}")
print(f"solution: {sol_pos:.10f}\n")

# ---------------------------------------------------------
# 2. Нахождение отрицательного корня на отрезке [-10.01, -10.00]
# ---------------------------------------------------------
k1_neg, k2_neg = 1000.0, 1006.009
lam_neg = -2.0 / (k1_neg + k2_neg)
alpha_neg = (k2_neg - k1_neg) / (k2_neg + k1_neg)

f_neg = lambda x: x - lam_neg * g(x)
x0_neg = -10.0

n_apr_neg = apriori(x0_neg, f_neg(x0_neg), epsilon, alpha_neg)
sol_neg, iter_neg = msa(f_neg, x0_neg, alpha_neg, epsilon)

print("=== Отрицательный корень (отрезок [-10.01, -10.00]) ===")
print(f"Параметр lambda: {lam_neg:.8f}")
print(f"Коэффициент сжатия alpha: {alpha_neg:.8f}")
print(f"apriori number of iterations: {n_apr_neg}")
print(f"aposteriori number of iterations: {iter_neg}")
print(f"solution: {sol_neg:.10f}")

# ---------------------------------------------------------
# Построение графиков функции g(x)
# ---------------------------------------------------------

# График 1: окрестность положительного корня
fig1, ax1 = plt.subplots(figsize=(7, 5))

x_pos_vals = np.linspace(0.0, 0.7, 200)
ax1.plot(x_pos_vals, g(x_pos_vals), label=r"$g(x) = x^4 + 10x^3 - 1$", color="blue")
ax1.axhline(0, color="black", linestyle="--", linewidth=1)
ax1.scatter([sol_pos], [0], color="red", zorder=5, label=f"x* = {sol_pos:.4f}")
ax1.set_title("Отделение положительного корня")
ax1.set_xlabel("x")
ax1.set_ylabel("g(x)")
ax1.grid(True)
ax1.legend()

fig1.tight_layout()
fig1.savefig("pic_positive_root.png", dpi=150)

# График 2: общий график функции на [-10.5, 1.5]
fig2, ax2 = plt.subplots(figsize=(7, 5))

x_all_vals = np.linspace(-10.5, 1.5, 500)
ax2.plot(x_all_vals, g(x_all_vals), label=r"$g(x) = x^4 + 10x^3 - 1$", color="green")
ax2.axhline(0, color="black", linestyle="--", linewidth=1)
ax2.scatter([sol_neg, sol_pos], [0, 0], color="red", zorder=5, label="Корни уравнения")
ax2.set_title("Общий график функции g(x)")
ax2.set_xlabel("x")
ax2.set_ylabel("g(x)")
ax2.grid(True)
ax2.legend()

fig2.tight_layout()
fig2.savefig("pic_general.png", dpi=150)

plt.show()
