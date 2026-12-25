import pandas as pd


def gauss_seidel(A, f, x0, eps=1e-5, max_iter=1000):
    n = len(f)

    # приведение к виду x = Bx + g делением i-го уравнения на a_ii:
    # b_ii = 0, b_ij = -a_ij / a_ii (i != j), g_i = f_i / a_ii
    B = [[0.0 if i == j else -A[i][j] / A[i][i] for j in range(n)] for i in range(n)]
    g = [f[i] / A[i][i] for i in range(n)]

    x = x0[:]
    history = [(0, x[:], float("nan"))]

    for k in range(1, max_iter + 1):
        x_new = x[:]
        for i in range(n):
            s = g[i]
            # уже найденные компоненты (k+1)-го приближения
            for j in range(i):
                s += B[i][j] * x_new[j]
            # ещё не обновлённые компоненты k-го приближения (b_ii = 0)
            for j in range(i + 1, n):
                s += B[i][j] * x[j]
            x_new[i] = s

        # критерий останова: ||x(k+1) - x(k)|| <= eps (кубическая норма)
        diff = max(abs(x_new[i] - x[i]) for i in range(n))
        history.append((k, x_new[:], diff))
        x = x_new
        if diff <= eps:
            break
    return x, history, B, g


def main():
    A = [
        [0.7277, -0.0958, 0.0192, 0.0383, 0.1341],
        [0.0996, 1.1394, 0.0000, -0.0766, 0.0766],
        [0.0575, 0.0000, 0.9154, -0.2681, 0.1532],
        [-0.1149, 0.2413, 0.0000, 0.9001, -0.0383],
        [0.4788, 0.0000, 0.1724, 0.0192, 1.0724],
    ]
    b = [1.4363, -1.6431, 6.0514, -3.4508, 5.5727]
    n = len(b)
    eps = 1e-5

    # решение системы, начальное приближение x(0) = b
    x, history, B, g = gauss_seidel(A, b, b, eps)

    # достаточные условия сходимости (достаточно одного из двух):
    # ||B||_I  = max_i sum_j |b_ij|  (по строкам)
    # ||B||_II = max_j sum_i |b_ij|  (по столбцам)
    norm_I = max(sum(abs(B[i][j]) for j in range(n)) for i in range(n))
    norm_II = max(sum(abs(B[i][j]) for i in range(n)) for j in range(n))

    # невязка решения
    r = [sum(A[i][j] * x[j] for j in range(n)) - b[i] for i in range(n)]

    # норма невязки (кубическая норма)
    norm_r = max(map(abs, r))

    print_tables(A, b, B, g, norm_I, norm_II, history, x, r, norm_r, eps)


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


def print_tables(A, b, B, g, norm_I, norm_II, history, x, r, norm_r, eps):
    n = len(b)
    idx = list(range(1, n + 1))
    cols = [f"x{j}" for j in idx]

    system = pd.DataFrame(A, index=idx, columns=cols)
    system["b"] = b
    show("1. Расширенная матрица [A | b]", system, "{:.4f}")

    canonical = pd.DataFrame(B, index=idx, columns=cols)
    canonical["g"] = g
    show(
        "2. Приведение к виду x = Bx + g (деление i-го уравнения на a_ii)",
        canonical + 0.0,
        "{:.6f}",
    )

    convergence = pd.DataFrame(
        {
            "Норма": ["||B||_I", "||B||_II"],
            "Значение": [norm_I, norm_II],
            "Условие < 1": [
                "выполнено" if v < 1 else "не выполнено" for v in (norm_I, norm_II)
            ],
        }
    )
    show(
        "3. Проверка достаточных условий сходимости",
        convergence,
        {"Значение": "{:.4f}"},
        index=False,
    )
    print(
        "Метод Гаусса-Зейделя сходится"
        if min(norm_I, norm_II) < 1
        else "Достаточное условие сходимости не выполнено"
    )

    iterations = pd.DataFrame(
        [xk + [diff] for _, xk, diff in history],
        index=[k for k, _, _ in history],
        columns=cols + ["||x(k)-x(k-1)||"],
    )
    fmt = {c: "{:.6f}" for c in cols}
    fmt["||x(k)-x(k-1)||"] = "{:.2e}"
    show(f"4. Итерации (x(0) = b, eps = {eps:g})", iterations, fmt)
    print(f"Число итераций: {history[-1][0]}")

    solution = pd.DataFrame({"x": x, "r = Ax - b": r}, index=[f"x{i}" for i in idx])
    show(
        "5. Решение и вектор невязки", solution, {"x": "{:.6f}", "r = Ax - b": "{:.2e}"}
    )

    summary = pd.DataFrame(
        {
            "Величина": ["||r||"],
            "Значение": [f"{norm_r:.2e}"],
        }
    )
    show("6. Норма невязки решения (кубическая норма)", summary, "{}", index=False)


if __name__ == "__main__":
    main()
