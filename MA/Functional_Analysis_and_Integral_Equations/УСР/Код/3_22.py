import math

import matplotlib.pyplot as plt
import numpy as np

# Параметры сетки и уравнения (Вариант 22)
# x(t) - lambda * \int_0^1 s*(t^2 - 1)*x(s) ds = t
a = 0.0
b = 1.0
step = 0.05
m = int((b - a) / step)  # m = 20
grid = np.linspace(a, b, m + 1)

lambda_0 = 0.5
epsilon = 1e-3

# Коэффициенты сжатия в C[0, 1] и L2[0, 1]
alpha_C = abs(lambda_0) / 2.0
alpha_L2 = abs(lambda_0) * math.sqrt(8.0 / 45.0)

# При x_0(t) = 0 имеем x_1(t) = t
# ||x_1 - x_0||_C = max_{t in [0,1]} |t| = 1
# ||x_1 - x_0||_L2 = (\int_0^1 t^2 dt)^(1/2) = 1 / sqrt(3)
norm_diff_C = 1.0
norm_diff_L2 = 1.0 / math.sqrt(3.0)


def apriori(norm_diff, eps, alpha):
    return math.floor(math.log(eps * (1.0 - alpha) / norm_diff, alpha)) + 1


n_apr_C = apriori(norm_diff_C, epsilon, alpha_C)
n_apr_L2 = apriori(norm_diff_L2, epsilon, alpha_L2)

print("=== Априорные оценки ===")
print(
    f"Пространство C[0, 1]: alpha = {alpha_C:.6f}, apriori number of iterations = {n_apr_C}"
)
print(
    f"Пространство L2[0, 1]: alpha = {alpha_L2:.6f}, apriori number of iterations = {n_apr_L2}\n"
)


# Вычисление интеграла \int_0^1 K(t_i, s) * x_{n-1}(s) ds по формуле Симпсона с шагом 0.05
def simpson(t_val, x_prev):
    f_vals = grid * (t_val**2 - 1.0) * x_prev
    result = f_vals[0] + f_vals[m]
    for i in range(1, m):
        if i % 2 == 1:
            result += 4.0 * f_vals[i]
        else:
            result += 2.0 * f_vals[i]
    return result * (step / 3.0)


def aposteriori(x_curr, x_prev, alpha):
    return (alpha / (1.0 - alpha)) * np.linalg.norm(x_curr - x_prev, np.inf)


# Итерационный процесс
iterations = 0
x_prev = np.zeros(m + 1)
x_curr = np.zeros(m + 1)

while True:
    iterations += 1
    for j in range(len(grid)):
        x_curr[j] = lambda_0 * simpson(grid[j], x_prev) + grid[j]
    post_error = aposteriori(x_curr, x_prev, alpha_C)
    if post_error <= epsilon:
        break
    x_prev = np.copy(x_curr)


# Точное аналитическое решение: x(t) = 4*lambda / (3*(lambda + 4)) * (t^2 - 1) + t
def x_actual(t):
    return (4.0 * lambda_0 / (3.0 * (lambda_0 + 4.0))) * (t**2 - 1.0) + t


print(f"iterations = {iterations}")
print(f"aposteriori error = {post_error:.8f}\n")
print("t\t\tx[approximate]\t\tx[actual]\t\t|diff|")
for i in range(len(grid)):
    t_val = grid[i]
    approx_val = x_curr[i]
    act_val = x_actual(t_val)
    diff_val = abs(approx_val - act_val)
    print(f"{t_val:.2f}\t\t{approx_val:.8f}\t\t{act_val:.8f}\t\t{diff_val:.2e}")

# Построение графика точного и приближенного решений
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_title("График точного и приближенного решений (Вариант 22)", fontsize=14)
ax.set_xlabel("t", fontsize=12)
ax.set_ylabel("x(t)", fontsize=12)
ax.grid(which="major", linewidth=1.0)
ax.grid(which="minor", linestyle="--", color="gray", linewidth=0.5)

ax.plot(
    grid,
    x_curr,
    "ro--",
    linewidth=1.5,
    markersize=5,
    label="Приближенное решение (Симпсон)",
)
ax.plot(grid, x_actual(grid), "b-", linewidth=2.0, label="Точное аналитическое решение")
ax.legend(fontsize=11)

plt.tight_layout()
plt.savefig("pic_4.png", dpi=150)
plt.show()
