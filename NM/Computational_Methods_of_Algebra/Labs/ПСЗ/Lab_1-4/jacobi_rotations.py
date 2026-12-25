import math

from danilevsky import (
    A_ORIG,
    build_symmetric_matrix,
    danilevsky,
    det_gauss,
    eval_char_poly,
    print_section,
    print_table,
)


def mat_vec(B, v):
    n = len(B)
    return [sum(B[i][j] * v[j] for j in range(n)) for i in range(n)]


def norm_inf(v):
    return max(abs(x) for x in v)


def normalize_last_coord(v):
    last = v[-1]
    if abs(last) < 1e-15:
        raise ZeroDivisionError("Последняя координата вектора близка к нулю")
    return [x / last for x in v]


def eigen_residual(B, x, lam):
    Bx = mat_vec(B, x)
    r = [Bx[i] - lam * x[i] for i in range(len(x))]
    return r, norm_inf(r)


def jacobi_rotations(B_in, eps=1e-5, max_iter=10000):
    n = len(B_in)
    B = [row[:] for row in B_in]
    Q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    iters = 0

    for it in range(1, max_iter + 1):
        sigma = [sum(B[i][j] ** 2 for j in range(n) if j != i) for i in range(n)]
        t2 = sum(sigma)
        if math.sqrt(t2) < eps:
            break

        k = max(range(n), key=lambda i: sigma[i])
        l = max((j for j in range(n) if j != k), key=lambda j: abs(B[k][j]))
        if k > l:
            k, l = l, k

        diff = B[k][k] - B[l][l]
        if abs(diff) < 1e-15:
            cos_p = math.sqrt(0.5)
            sin_p = math.sqrt(0.5) if B[k][l] >= 0.0 else -math.sqrt(0.5)
        else:
            mu = (2.0 * B[k][l]) / diff
            root = math.sqrt(1.0 + mu * mu)
            cos_p = math.sqrt(0.5 * (1.0 + 1.0 / root))
            sign_mu = 1.0 if mu >= 0.0 else -1.0
            sin_p = sign_mu * math.sqrt(0.5 * (1.0 - 1.0 / root))

        D = [row[:] for row in B]
        for i in range(n):
            D[i][k] = B[i][k] * cos_p + B[i][l] * sin_p
            D[i][l] = -B[i][k] * sin_p + B[i][l] * cos_p
            q_ik, q_il = Q[i][k], Q[i][l]
            Q[i][k] = q_ik * cos_p + q_il * sin_p
            Q[i][l] = -q_ik * sin_p + q_il * cos_p

        C = [row[:] for row in D]
        for i in range(n):
            C[k][i] = D[k][i] * cos_p + D[l][i] * sin_p
            C[l][i] = -D[k][i] * sin_p + D[l][i] * cos_p
        C[k][l] = 0.0
        C[l][k] = 0.0
        B = C
        iters = it

    lambdas = [B[i][i] for i in range(n)]
    unit_vectors = [[Q[r][i] for r in range(n)] for i in range(n)]
    vectors = [normalize_last_coord(u) for u in unit_vectors]
    t_final = math.sqrt(sum(B[i][j] ** 2 for i in range(n) for j in range(n) if j != i))
    return lambdas, vectors, unit_vectors, iters, t_final


def main():
    B = build_symmetric_matrix(A_ORIG)
    n = len(B)
    p, _ = danilevsky(B)
    lambdas, vectors, unit_vecs, iters, t_final = jacobi_rotations(B, eps=1e-5)

    det_B = det_gauss(A_ORIG) ** 2
    prod_lam = math.prod(lambdas)
    err_prod_det = abs(prod_lam - det_B)
    err_prod_p5 = abs(prod_lam - p[-1])

    q_theor_t2 = 1.0 - 2.0 / (n * (n - 1))
    q_theor_t = math.sqrt(q_theor_t2)

    print_section("2. ИТЕРАЦИОННЫЙ МЕТОД ВРАЩЕНИЙ (ЯКОБИ)")

    info_rows = [
        ["Число итераций K (ε = 1e-5)", str(iters)],
        ["Итоговая √t²(B^(K))", f"{t_final:.4e}"],
        ["Сумма собственных значений Σλ_i", f"{sum(lambdas):.10f}"],
        ["Произведение Πλ_i", f"{prod_lam:.12f}"],
        ["Погрешность |Πλ_i - det(A^T A)|", f"{err_prod_det:.4e}"],
        ["Расхождение |Πλ_i - p_5|", f"{err_prod_p5:.4e}"],
        ["Теорет. знаменатель q_вращ (для t²)", f"{q_theor_t2:.4f}"],
        ["Теорет. знаменатель q_вращ (для √t²)", f"{q_theor_t:.4f}"],
    ]
    print_table(
        ["Показатель", "Значение"],
        info_rows,
        title="Параметры сходимости и контроль спектра",
        aligns=["l", "r"],
        separators={2, 6},
    )

    headers = ["Величина"] + [f"i = {i + 1}" for i in range(n)]
    spec_rows = [["λ_i"] + [f"{lam:.10f}" for lam in lambdas]]
    for row in range(n):
        spec_rows.append(
            [f"x_(i,{row + 1})"] + [f"{vectors[col][row]:+.6f}" for col in range(n)]
        )
    print_table(
        headers,
        spec_rows,
        title="Спектр и собственные векторы матрицы B = A^T A (в порядке диагонали)",
        aligns=["c"] + ["r"] * n,
        separators={1},
    )

    phis = [eval_char_poly(p, lam) for lam in lambdas]
    res_vecs = []
    nr_norm_list = []
    nr_raw_list = []
    for i in range(n):
        r_i, nr_i = eigen_residual(B, vectors[i], lambdas[i])
        _, nr_raw_i = eigen_residual(B, unit_vecs[i], lambdas[i])
        res_vecs.append(r_i)
        nr_norm_list.append(nr_i)
        nr_raw_list.append(nr_raw_i)

    res_rows = [["φ_i"] + [f"{val:+.4e}" for val in phis]]
    for row in range(n):
        res_rows.append(
            [f"r_(i,{row + 1})"] + [f"{res_vecs[col][row]:+.4e}" for col in range(n)]
        )
    res_rows.append(["‖r_i^вращ‖_I"] + [f"{val:.4e}" for val in nr_norm_list])
    res_rows.append(["‖r_i^б/н‖_I"] + [f"{val:.4e}" for val in nr_raw_list])

    print_table(
        headers,
        res_rows,
        title="Невязки многочлена φ_i и векторы невязок r_i^вращ (б/н — без нормировки)",
        aligns=["c"] + ["r"] * n,
        separators={1, 6},
    )


if __name__ == "__main__":
    main()
