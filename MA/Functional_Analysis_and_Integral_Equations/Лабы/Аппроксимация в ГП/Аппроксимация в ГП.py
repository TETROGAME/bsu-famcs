"""Аппроксимация в гильбертовых пространствах, вариант 22 (задание 4 - вариант 4.11)."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from numpy.polynomial import chebyshev as C
from numpy.polynomial import legendre as L
from scipy.integrate import quad
from scipy.special import zeta

OUT = ""


def plot(t, x, curves, title, name):
    plt.figure(figsize=(8, 5))
    plt.plot(t, x, "k", lw=2.5, label="x(t)")
    for y, lab, st in curves:
        plt.plot(t, y, st, lw=1.5, label=lab)
    plt.title(title)
    plt.xlabel("t")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT + name, dpi=130)
    plt.close()


def task1():  # x = 2t^2 + 4|t|, Лежандр, eps = 1e-4 (аналитические коэффициенты)
    eps, Kmax = 1e-4, 400000
    # P_k(0) по рекуррентности: P_k(0) = -(k-1)/k * P_{k-2}(0)
    P0 = np.zeros(Kmax + 1)
    P0[0] = 1
    for k in range(2, Kmax + 1, 2):
        P0[k] = -(k - 1) / k * P0[k - 2]
    # int_0^1 t P_k dt = -P_k(0)/((k-1)(k+2)) для чётных k>=2  =>  для k>=4:
    # C_k = (2k+1)/2 * 4 * 2 * (-P_k(0)/((k-1)(k+2))) = -4(2k+1)P_k(0)/((k-1)(k+2))
    Ck = np.zeros(Kmax + 1)
    k = np.arange(4, Kmax + 1, 2)
    Ck[k] = -4 * (2 * k + 1) * P0[k] / ((k - 1) * (k + 2))
    Ck[0] = 8 / 3  # 2/3 (из 2t^2) + 2 (из 4|t|)
    Ck[2] = 23 / 6  # 4/3 (из 2t^2) + 5/2 (из 4|t|)

    # остаток ряда считаем суммой хвоста (без вычитания из ||x||^2)
    terms = 2 / (2 * np.arange(Kmax + 1) + 1) * Ck**2
    err = np.sqrt(np.clip(np.cumsum(terms[::-1])[::-1] - terms, 0, None))
    n = int(np.argmax(err < eps))
    print(f"Задание 1.22: n = {n}, ||x - p_n|| = {err[n]:.3e}")

    t = np.linspace(-1, 1, 2001)
    n_low = 3  # грубое приближение (парабола) для наглядности на графике
    plot(
        t,
        2 * t**2 + 4 * np.abs(t),
        [
            (L.legval(t, Ck[: n_low + 1]), f"p_{n_low}(t) (грубо)", "b:"),
            (L.legval(t, Ck[: n + 1]), f"p_{n}(t)", "r--"),
        ],
        f"Задание 1.22: x = 2t² + 4|t|, Лежандр, n={n}",
        "task1.png",
    )


def task2():  # x = 2t^5 + 2|t| sin(t/5), Чебышёв 1-го рода, n <= 5
    x = lambda t: 2 * t**5 + 2 * np.abs(t) * np.sin(t / 5)
    I = lambda g: quad(
        g, 0, np.pi, points=[np.pi / 2], epsabs=1e-13, epsrel=1e-13, limit=200
    )[0]
    Ck = np.array(
        [I(lambda th: x(np.cos(th))) / np.pi]
        + [
            2 / np.pi * I(lambda th, k=k: x(np.cos(th)) * np.cos(k * th))
            for k in range(1, 6)
        ]
    )
    eps2 = I(lambda th: x(np.cos(th)) ** 2) - np.pi / 2 * (
        2 * Ck[0] ** 2 + np.sum(Ck[1:] ** 2)
    )
    print(
        "Задание 2.22: S_5 =",
        " + ".join(
            f"({c:.6f})t^{i}" for i, c in enumerate(C.cheb2poly(Ck)) if abs(c) > 1e-12
        ),
        f"; eps^2 = {eps2:.4e}",
    )
    t = np.linspace(-1, 1, 2001)
    plot(
        t,
        x(t),
        [
            (C.chebval(t, Ck[:4]), "S₃(t) (грубо, n=3)", "b:"),
            (C.chebval(t, Ck), "S₅(t) (n=5)", "r--"),
        ],
        "Задание 2.22: x = 2t⁵ + 2|t|sin(t/5), Чебышёв, n=5",
        "task2.png",
    )


def task3():  # x = ln|sin(t/2)|, тригонометрия, eps = 1e-2;  S_n = -ln2 - sum cos(kt)/k
    eps = 1e-2
    n = int(np.pi / eps**2) - 200
    while np.sqrt(np.pi * zeta(2, n + 1)) >= eps:  # ||x-S_n||^2 = pi * sum_{k>n} 1/k^2
        n += 1
    print(f"Задание 3.22: n = {n}, ||x - S_n|| = {np.sqrt(np.pi * zeta(2, n + 1)):.3e}")
    t = np.linspace(-np.pi, np.pi, 2000)  # t = 0 не попадает в сетку

    # Грубое приближение при малом числе членов (n_low = 3)
    n_low = 10
    k_low = np.arange(1, n_low + 1)
    s_low = (np.cos(np.outer(k_low, t)) / k_low[:, None]).sum(axis=0)

    s = np.zeros_like(t)
    for k0 in range(1, n + 1, 2000):
        k = np.arange(k0, min(k0 + 2000, n + 1))
        s += (np.cos(np.outer(k, t)) / k[:, None]).sum(axis=0)
    plot(
        t,
        np.log(np.abs(np.sin(t / 2))),
        [
            (-np.log(2) - s_low, f"S_{n_low}(t) (грубо)", "b:"),
            (-np.log(2) - s, f"S_{n}(t)", "r--"),
        ],
        f"Задание 3.22: x = ln|sin(t/2)|, тригонометрический ряд, n={n}",
        "task3.png",
    )


def task4():  # x = 6cos3t + sin2t, N = 16
    N = 16
    x = lambda t: 6 * np.cos(3 * t) + np.sin(2 * t)

    # --- Тригонометрическое приближение ---
    xg, wg = L.leggauss(600)
    k = np.arange(1, N + 1)
    a0 = np.sum(wg * x(xg))
    a = (wg * x(xg)) @ np.cos(np.pi * np.outer(xg, k))
    b = (wg * x(xg)) @ np.sin(np.pi * np.outer(xg, k))

    S1 = (
        lambda t: a0 / 2
        + np.cos(np.pi * np.outer(t, k)) @ a
        + np.sin(np.pi * np.outer(t, k)) @ b
    )

    # Грубое тригонометрическое приближение (N_low = 3)
    N_low = 3
    k_low = k[:N_low]
    a_low = a[:N_low]
    b_low = b[:N_low]
    S1_low = (
        lambda t: a0 / 2
        + np.cos(np.pi * np.outer(t, k_low)) @ a_low
        + np.sin(np.pi * np.outer(t, k_low)) @ b_low
    )

    # --- Приближение полиномами Чебышёва ---
    Mn = N  # число узлов по конспекту
    j = np.arange(1, Mn + 1)
    tj = np.cos((2 * j - 1) * np.pi / (2 * Mn))
    c = np.array(
        [np.mean(x(tj))]
        + [
            2 / Mn * np.sum(x(tj) * np.cos(m * (2 * j - 1) * np.pi / (2 * Mn)))
            for m in range(1, N + 1)
        ]
    )

    t = np.linspace(-1, 1, 20001)
    print(
        f"Задание 4.11: max-ошибка: тригонометрия {np.max(np.abs(x(t) - S1(t))):.3e}, "
        f"Чебышёв {np.max(np.abs(x(t) - C.chebval(t, c))):.3e}"
    )

    plot(
        t,
        x(t),
        [
            (C.chebval(t, c[: N_low + 1]), f"Чебышёв, N={N_low} (грубо)", "b:"),
            (S1_low(t), f"Тригонометрия, N={N_low} (грубо)", "m:"),
            (S1(t), "Тригонометрия, N=16", "r--"),
            (C.chebval(t, c), "Чебышёв, N=16", "g-."),
        ],
        "Задание 4.11: x = 6cos3t + sin2t, N=16",
        "task4.png",
    )


if __name__ == "__main__":
    task1()
    task2()
    task3()
    task4()
