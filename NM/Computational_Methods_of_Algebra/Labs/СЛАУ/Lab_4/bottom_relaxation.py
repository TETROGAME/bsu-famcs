import pandas as pd


def transition_matrix(A, omega):
    """Матрица перехода B_omega = (D + omega*L)^(-1) * ((1 - omega)*D - omega*U)."""
    n = len(A)
    B = [[0.0] * n for _ in range(n)]
    for j in range(n):
        for i in range(n):
            if i == j:
                rhs = (1.0 - omega) * A[i][i]
            elif j > i:
                rhs = -omega * A[i][j]
            else:
                rhs = 0.0
            s = sum(omega * A[i][p] * B[p][j] for p in range(i))
            B[i][j] = (rhs - s) / A[i][i]
    return B


def lower_relaxation(A, b, x0, omega, eps=1e-5, max_iter=10000):
    if not (0.0 < omega < 1.0):
        raise ValueError("Для метода нижней релаксации требуется 0 < omega < 1")

    n = len(b)
    for i in range(n):
        if abs(A[i][i]) < 1e-15:
            raise ZeroDivisionError(f"Нулевой диагональный элемент a[{i + 1}][{i + 1}]")

    B_omega = transition_matrix(A, omega)

    x = x0[:]
    history = [(0, x[:], float("nan"))]

    for k in range(1, max_iter + 1):
        x_old = x[:]
        for i in range(n):
            # уже обновлённые компоненты (k+1)-го приближения (j < i)
            # и ещё не обновлённые компоненты k-го приближения (j > i)
            s = sum(A[i][j] * x[j] for j in range(i)) + sum(
                A[i][j] * x_old[j] for j in range(i + 1, n)
            )
            x_gs = (b[i] - s) / A[i][i]
            x[i] = (1.0 - omega) * x_old[i] + omega * x_gs

        # критерий останова: ||x(k+1) - x(k)||_I <= eps (кубическая норма)
        diff = max(abs(x[i] - x_old[i]) for i in range(n))
        history.append((k, x[:], diff))
        if diff <= eps:
            break

    return x, history, B_omega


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
    omegas = [0.8, 0.5]

    idx = list(range(1, n + 1))
    cols = [f"x{j}" for j in idx]

    system = pd.DataFrame(A, index=idx, columns=cols)
    system["b"] = b
    show("1. Расширенная матрица [A | b]", system, "{:.4f}")

    # проверка строгого диагонального преобладания по строкам
    diag_rows = []
    for i in range(n):
        diag = abs(A[i][i])
        off_diag = sum(abs(A[i][j]) for j in range(n) if j != i)
        diag_rows.append(
            {
                "i": i + 1,
                "|a_ii|": diag,
                "sum |a_ij| (j!=i)": off_diag,
                "Запас": diag - off_diag,
                "Строгое преобл.": "выполнено" if diag > off_diag else "не выполнено",
            }
        )
    show(
        "2. Проверка диагонального преобладания матрицы A",
        pd.DataFrame(diag_rows),
        {"|a_ii|": "{:.4f}", "sum |a_ij| (j!=i)": "{:.4f}", "Запас": "{:.4f}"},
        index=False,
    )

    results = []
    for omega in omegas:
        x, history, B_omega = lower_relaxation(A, b, b, omega, eps)

        norm_I = max(sum(abs(B_omega[i][j]) for j in range(n)) for i in range(n))
        norm_II = max(sum(abs(B_omega[i][j]) for i in range(n)) for j in range(n))

        r = [sum(A[i][j] * x[j] for j in range(n)) - b[i] for i in range(n)]
        norm_r = max(map(abs, r))

        print_omega_tables(omega, B_omega, norm_I, norm_II, history, x, r, norm_r, eps)
        results.append(
            {
                "w": omega,
                "Итерации K": history[-1][0],
                "||B_w||_I": norm_I,
                "||B_w||_II": norm_II,
                "||x(K)-x(K-1)||_I": history[-1][2],
                "||r||_I": norm_r,
            }
        )

    comparison = pd.DataFrame(results)
    show(
        "Сравнение результатов метода нижней релаксации при разных omega",
        comparison,
        {
            "w": "{:.2f}",
            "Итерации K": "{:d}",
            "||B_w||_I": "{:.4f}",
            "||B_w||_II": "{:.4f}",
            "||x(K)-x(K-1)||_I": "{:.2e}",
            "||r||_I": "{:.2e}",
        },
        index=False,
    )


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


def print_omega_tables(omega, B_omega, norm_I, norm_II, history, x, r, norm_r, eps):
    n = len(x)
    idx = list(range(1, n + 1))
    cols = [f"x{j}" for j in idx]

    print(f"\n{'=' * 72}\nМЕТОД НИЖНЕЙ РЕЛАКСАЦИИ: omega = {omega:g}\n{'=' * 72}")

    B_df = pd.DataFrame(B_omega, index=idx, columns=cols)
    show(f"Матрица перехода B_omega (omega = {omega:g})", B_df + 0.0, "{:.6f}")

    convergence = pd.DataFrame(
        {
            "Норма": ["||B_w||_I", "||B_w||_II"],
            "Значение": [norm_I, norm_II],
            "Условие < 1": [
                "выполнено" if v < 1 else "не выполнено" for v in (norm_I, norm_II)
            ],
        }
    )
    show(
        "Проверка достаточных условий сходимости",
        convergence,
        {"Значение": "{:.4f}"},
        index=False,
    )
    print(
        "Метод нижней релаксации сходится"
        if min(norm_I, norm_II) < 1
        else "Достаточное условие по нормам B_w не выполнено"
    )

    iterations = pd.DataFrame(
        [xk + [diff] for _, xk, diff in history],
        index=[k for k, _, _ in history],
        columns=cols + ["||x(k)-x(k-1)||"],
    )
    fmt = {c: "{:.6f}" for c in cols}
    fmt["||x(k)-x(k-1)||"] = "{:.2e}"
    show(f"Итерации (x(0) = b, omega = {omega:g}, eps = {eps:g})", iterations, fmt)
    print(f"Число итераций: {history[-1][0]}")

    solution = pd.DataFrame({"x": x, "r = Ax - b": r}, index=[f"x{i}" for i in idx])
    show("Решение и вектор невязки", solution, {"x": "{:.6f}", "r = Ax - b": "{:.2e}"})

    summary = pd.DataFrame({"Величина": ["||r||_I"], "Значение": [f"{norm_r:.2e}"]})
    show("Норма невязки решения (кубическая норма)", summary, "{}", index=False)


if __name__ == "__main__":
    main()
