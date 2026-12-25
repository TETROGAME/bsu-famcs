A_ORIG = [
    [ 0.7277, -0.0958,  0.0192,  0.0383,  0.1341],
    [ 0.0996,  1.1394,  0.0000, -0.0766,  0.0766],
    [ 0.0575,  0.0000,  0.9154, -0.2681,  0.1532],
    [-0.1149,  0.2413,  0.0000,  0.9001, -0.0383],
    [ 0.4788,  0.0000,  0.1724,  0.0192,  1.0724],
]


def print_section(title):
    width = max(len(title) + 4, 72)
    print("\n" + "═" * width)
    print(f"  {title}")
    print("═" * width)


def print_table(headers, rows, title=None, aligns=None, separators=None):
    str_headers = [str(h) for h in headers]
    str_rows = [[str(c) for c in row] for row in rows]
    ncols = len(str_headers)

    if aligns is None:
        aligns = ["l"] + ["r"] * (ncols - 1)
    sep_set = set(separators) if separators else set()

    widths = [len(h) for h in str_headers]
    for row in str_rows:
        for j, cell in enumerate(row):
            if len(cell) > widths[j]:
                widths[j] = len(cell)

    def hline(left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def fmt_row(cells, row_aligns):
        parts = []
        for cell, w, al in zip(cells, widths, row_aligns):
            if al == "l":
                s = cell.ljust(w)
            elif al == "c":
                s = cell.center(w)
            else:
                s = cell.rjust(w)
            parts.append(f" {s} ")
        return "│" + "│".join(parts) + "│"

    if title:
        print(f"\n{title}")
    print(hline("┌", "┬", "┐"))
    print(fmt_row(str_headers, ["c"] * ncols))
    print(hline("├", "┼", "┤"))
    for idx, row in enumerate(str_rows):
        if idx in sep_set:
            print(hline("├", "┼", "┤"))
        print(fmt_row(row, aligns))
    print(hline("└", "┴", "┘"))


def clean_zero(val, tol=1e-11):
    return 0.0 if abs(val) < tol else val


def build_symmetric_matrix(A):
    n = len(A)
    return [
        [sum(A[k][i] * A[k][j] for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def det_gauss(M_in):
    n = len(M_in)
    M = [row[:] for row in M_in]
    sign = 1.0
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(M[i][k]))
        if piv != k:
            M[k], M[piv] = M[piv], M[k]
            sign = -sign
        for i in range(k + 1, n):
            factor = M[i][k] / M[k][k]
            for j in range(k + 1, n):
                M[i][j] -= factor * M[k][j]
    det = sign
    for i in range(n):
        det *= M[i][i]
    return det


def danilevsky(B_in, eps=1e-15):
    n = len(B_in)
    B = [row[:] for row in B_in]

    for row in range(n - 1, 0, -1):
        k = row - 1
        if abs(B[row][k]) < eps:
            swap_idx = -1
            for j in range(k - 1, -1, -1):
                if abs(B[row][j]) > eps:
                    swap_idx = j
                    break
            if swap_idx == -1:
                raise ValueError("Матрица распадается на блоки Фробениуса")
            for r in range(n):
                B[r][k], B[r][swap_idx] = B[r][swap_idx], B[r][k]
            B[k], B[swap_idx] = B[swap_idx], B[k]

        pivot = B[row][k]
        m_row = [
            (1.0 / pivot) if j == k else (-B[row][j] / pivot)
            for j in range(n)
        ]

        D = [r[:] for r in B]
        for i in range(n):
            b_ik = B[i][k]
            for j in range(n):
                if j != k:
                    D[i][j] = B[i][j] + b_ik * m_row[j]
            D[i][k] = b_ik * m_row[k]

        B_new = [r[:] for r in D]
        for j in range(n):
            B_new[k][j] = sum(B[row][s] * D[s][j] for s in range(n))

        B = B_new

    p = B[0][:]
    return p, B


def eval_char_poly(p, lam):
    val = 1.0
    for pk in p:
        val = val * lam - pk
    return val


def main():
    B = build_symmetric_matrix(A_ORIG)
    n = len(B)
    p, Phi = danilevsky(B)
    sp_B = sum(B[i][i] for i in range(n))
    det_A = det_gauss(A_ORIG)
    det_B = det_A ** 2
    err_sp = abs(p[0] - sp_B)
    err_p5 = abs(p[-1] - det_B)

    print_section("1. МЕТОД ДАНИЛЕВСКОГО")

    col_headers = ["Строка"] + [f"j = {j + 1}" for j in range(n)]
    b_rows = [
        [f"i = {i + 1}"] + [f"{B[i][j]:.8f}" for j in range(n)]
        for i in range(n)
    ]
    print_table(col_headers, b_rows, title="Симметричная матрица B = A^T A", aligns=["c"] + ["r"] * n)

    phi_rows = []
    for i in range(n):
        fmt = "{:.10f}" if i == 0 else "{:.6f}"
        phi_rows.append(
            [f"i = {i + 1}"] + [fmt.format(clean_zero(Phi[i][j])) for j in range(n)]
        )
    print_table(
        col_headers,
        phi_rows,
        title="Каноническая матрица Фробениуса Φ (1-я строка — коэффициенты p_1…p_5)",
        aligns=["c"] + ["r"] * n,
    )

    ctrl_rows = [
        ["След Sp(B)", f"{sp_B:.12f}"],
        ["Коэффициент p_1", f"{p[0]:.12f}"],
        ["Погрешность |p_1 - Sp(B)|", f"{err_sp:.4e}"],
        ["Определитель det(A)", f"{det_A:.12f}"],
        ["Определитель det(A^T A) = (det A)²", f"{det_B:.12f}"],
        ["Свободный член p_5", f"{p[-1]:.12f}"],
        ["Погрешность |p_5 - det(A^T A)|", f"{err_p5:.4e}"],
    ]
    print_table(
        ["Показатель", "Значение"],
        ctrl_rows,
        title="Контроль вычислений",
        aligns=["l", "r"],
        separators={3},
    )


if __name__ == "__main__":
    main()
