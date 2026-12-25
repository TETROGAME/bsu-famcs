import pandas as pd


def counter_sweep(A, f):
    n = len(f)
    d = [A[i][i] for i in range(n)]
    a = [0.0] + [-A[i][i - 1] for i in range(1, n)]
    c = [-A[i][i + 1] for i in range(n - 1)] + [0.0]

    # узел стыковки m (нумерация с нуля)
    m = min(n // 2, n - 2)

    alpha = [0.0] * (n + 1)
    beta = [0.0] * (n + 1)
    xi = [0.0] * (n + 1)
    eta = [0.0] * (n + 1)

    # левая прогонка
    for i in range(m + 1):
        p = d[i] - a[i] * alpha[i]
        alpha[i + 1] = c[i] / p
        beta[i + 1] = (f[i] + a[i] * beta[i]) / p

    # правая прогонка
    for i in range(n - 1, m, -1):
        q = d[i] - c[i] * xi[i + 1]
        xi[i] = a[i] / q
        eta[i] = (f[i] + c[i] * eta[i + 1]) / q

    # стыковка и обратный ход
    x = [0.0] * n
    x[m] = (beta[m + 1] + alpha[m + 1] * eta[m + 1]) / (1 - alpha[m + 1] * xi[m + 1])
    for i in range(m - 1, -1, -1):
        x[i] = alpha[i + 1] * x[i + 1] + beta[i + 1]
    for i in range(m + 1, n):
        x[i] = xi[i] * x[i - 1] + eta[i]
    return x, alpha, beta, xi, eta


def determinant(A):
    n = len(A)
    theta = [1.0, A[0][0]]
    for k in range(1, n):
        t = A[k - 1][k] * A[k][k - 1]
        theta.append(A[k][k] * theta[k] - t * theta[k - 1])
    return theta[n]


def main():
    A = [
        [0.7277, -0.0958, 0.0000, 0.0000, 0.0000],
        [0.0996, 1.1394, 0.0000, 0.0000, 0.0000],
        [0.0000, 0.0000, 0.9154, -0.2681, 0.0000],
        [0.0000, 0.0000, 0.0000, 0.9001, -0.0383],
        [0.0000, 0.0000, 0.0000, 0.0192, 1.0724],
    ]
    b = [1.4363, -1.6431, 6.0514, -3.4508, 5.5727]
    n = len(b)

    # решение системы (и прогоночные коэффициенты)
    x, alpha, beta, xi, eta = counter_sweep(A, b)

    # # обратная матрица: n запусков для столбцов E
    # A_inv = [[0.0] * n for _ in range(n)]
    # for j in range(n):
    #     e = [1.0 if i == j else 0.0 for i in range(n)]
    #     col = counter_sweep(A, e)[0]
    #     for i in range(n):
    #         A_inv[i][j] = col[i]

    # # определитель
    # det_A = determinant(A)

    # невязка решения
    r = [sum(A[i][j] * x[j] for j in range(n)) - b[i] for i in range(n)]
    # R = [
    #     [
    #         sum(A[i][k] * A_inv[k][j] for k in range(n)) - (1.0 if i == j else 0.0)
    #         for j in range(n)
    #     ]
    #     for i in range(n)
    # ]

    # норма невязки (кубическая норма)
    # norm_A = max(sum(map(abs, row)) for row in A)
    # norm_A_inv = max(sum(map(abs, row)) for row in A_inv)
    norm_r = max(map(abs, r))
    # norm_R = max(sum(map(abs, row)) for row in R)
    # nu = norm_A * norm_A_inv

    print_tables(A, b, x, alpha, beta, xi, eta, r, norm_r)

    # прежний вызов (с обратной матрицей, определителем, R и обусловленностью)
    # print_tables(
    #     A,
    #     b,
    #     x,
    #     alpha,
    #     beta,
    #     xi,
    #     eta,
    #     A_inv,
    #     det_A,
    #     r,
    #     R,
    #     norm_A,
    #     norm_A_inv,
    #     norm_r,
    #     norm_R,
    #     nu,
    # )


def grid(df, fmt="{:.4f}", index=True):
    """Таблица с границами. fmt - формат чисел (строка или
    словарь {столбец: формат})."""

    def cell(col, v):
        if isinstance(v, str):
            return v
        if pd.isna(v):
            return "—"
        f = fmt.get(col, "{}") if isinstance(fmt, dict) else fmt
        return f.format(v)

    head = ([""] if index else []) + [str(c) for c in df.columns]
    body = [
        ([str(i)] if index else []) + [cell(c, v) for c, v in zip(df.columns, row)]
        for i, row in zip(df.index, df.to_numpy(dtype=object))
    ]
    w = [max(len(r[k]) for r in [head] + body) for k in range(len(head))]

    def line(l, m, r):
        return l + m.join("─" * (x + 2) for x in w) + r

    def row(cells, is_head=False):
        out = []
        for k, (x, wk) in enumerate(zip(cells, w)):
            centered = is_head or (k == 0 and index)
            out.append(" " + (x.center(wk) if centered else x.rjust(wk)) + " ")
        return "│" + "│".join(out) + "│"

    print(line("┌", "┬", "┐"))
    print(row(head, True))
    print(line("├", "┼", "┤"))
    for r in body:
        print(row(r))
    print(line("└", "┴", "┘"))


def show(title, df, fmt, index=True):
    print(f"\n{title}")
    grid(df, fmt, index)


def print_tables(A, b, x, alpha, beta, xi, eta, r, norm_r):
    # прежняя сигнатура:
    # def print_tables(A, b, x, alpha, beta, xi, eta, A_inv, det_A, r, R,
    #                  norm_A, norm_A_inv, norm_r, norm_R, nu):
    n = len(b)
    m = min(n // 2, n - 2)
    idx = list(range(1, n + 1))
    d = [A[i][i] for i in range(n)]
    a = [0.0] + [A[i][i - 1] for i in range(1, n)]
    c = [A[i][i + 1] for i in range(n - 1)] + [0.0]
    nan = float("nan")

    system = pd.DataFrame(A, index=idx, columns=[f"x{j}" for j in idx])
    system["b"] = b
    show("1. Расширенная матрица [A | b]", system, "{:.4f}")

    # dominance = pd.DataFrame(
    #     {
    #         "|d_i|": [abs(v) for v in d],
    #         "|a_i|+|c_i|": [abs(a[i]) + abs(c[i]) for i in range(n)],
    #     },
    #     index=idx,
    # )
    # dominance["запас"] = dominance["|d_i|"] - dominance["|a_i|+|c_i|"]
    # dominance["условие"] = [
    #     "выполнено" if v >= 0 else "не выполнено" for v in dominance["запас"]
    # ]
    # show("2. Проверка диагонального преобладания", dominance, "{:.4f}")
    # print(
    #     "Нулевые a_i в строках:",
    #     [i + 1 for i in range(1, n) if a[i] == 0],
    #     "| нулевые c_i в строках:",
    #     [i + 1 for i in range(n - 1) if c[i] == 0],
    # )

    # alpha_k, beta_k определены для k = 2..m+2,
    # xi_k, eta_k - для k = m+2..n
    coeffs = (
        pd.DataFrame(
            {
                "alpha": [alpha[k - 1] if 2 <= k <= m + 2 else nan for k in idx],
                "beta": [beta[k - 1] if 2 <= k <= m + 2 else nan for k in idx],
                "xi": [xi[k - 1] if k >= m + 2 else nan for k in idx],
                "eta": [eta[k - 1] if k >= m + 2 else nan for k in idx],
            },
            index=idx,
        )
        + 0.0
    )
    show(f"3. Прогоночные коэффициенты (узел стыковки m = {m + 1})", coeffs, "{:.6f}")

    solution = pd.DataFrame({"x": x, "r = Ax - b": r}, index=[f"x{i}" for i in idx])
    show(
        "4. Решение и вектор невязки", solution, {"x": "{:.6f}", "r = Ax - b": "{:.2e}"}
    )

    # show(
    #     "5. Обратная матрица A^(-1)",
    #     pd.DataFrame(A_inv, index=idx, columns=idx),
    #     "{:.4f}",
    # )
    # show(
    #     "6. Невязка обратной матрицы R = A*A^(-1) - E",
    #     pd.DataFrame(R, index=idx, columns=idx),
    #     "{:.4e}",
    # )

    summary = pd.DataFrame(
        {
            "Величина": ["||r||"],
            "Значение": [f"{norm_r:.2e}"],
        }
    )
    show("5. Норма невязки решения (кубическая норма)", summary, "{}", index=False)

    # прежняя итоговая таблица:
    # summary = pd.DataFrame(
    #     {
    #         "Величина": ["det A", "||A||", "||A^(-1)||", "nu(A)", "||r||", "||R||"],
    #         "Значение": [
    #             f"{det_A:.6f}",
    #             f"{norm_A:.6f}",
    #             f"{norm_A_inv:.6f}",
    #             f"{nu:.6f}",
    #             f"{norm_r:.2e}",
    #             f"{norm_R:.2e}",
    #         ],
    #     }
    # )
    # show("7. Итоговые характеристики (кубическая норма)", summary, "{}", index=False)


if __name__ == "__main__":
    main()
