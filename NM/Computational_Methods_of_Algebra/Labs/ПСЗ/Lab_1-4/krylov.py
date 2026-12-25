from danilevsky import (
    A_ORIG,
    build_symmetric_matrix,
    danilevsky,
    print_section,
    print_table,
)
from jacobi_rotations import (
    eigen_residual,
    jacobi_rotations,
    mat_vec,
    norm_inf,
    normalize_last_coord,
)


def krylov_vectors(B, c0=None):
    n = len(B)
    if c0 is None:
        c0 = [1.0] + [0.0] * (n - 1)
    c_seq = [c0[:]]
    for _ in range(n - 1):
        c_seq.append(mat_vec(B, c_seq[-1]))
    return c_seq


def krylov_eigenvectors(B, lambdas, p_coeffs, c0=None):
    n = len(B)
    c_seq = krylov_vectors(B, c0=c0)
    vectors = []

    for lam in lambdas:
        beta = [1.0]
        for j in range(1, n):
            beta.append(lam * beta[-1] - p_coeffs[j - 1])
        x_raw = [
            sum(beta[j] * c_seq[n - 1 - j][row] for j in range(n))
            for row in range(n)
        ]
        vectors.append(normalize_last_coord(x_raw))

    return vectors


def main():
    B = build_symmetric_matrix(A_ORIG)
    n = len(B)
    p, _ = danilevsky(B)
    lambdas, vecs_jac, _, _, _ = jacobi_rotations(B, eps=1e-5)
    vecs_kr = krylov_eigenvectors(B, lambdas, p)

    print_section("3. МЕТОД КРЫЛОВА (СОБСТВЕННЫЕ ВЕКТОРЫ)")

    headers = ["Величина"] + [f"i = {i + 1}" for i in range(n)]
    vec_rows = [["λ_i"] + [f"{lam:.10f}" for lam in lambdas]]
    for row in range(n):
        vec_rows.append([f"x_(i,{row + 1})^Кр"] + [f"{vecs_kr[col][row]:+.6f}" for col in range(n)])
    print_table(
        headers,
        vec_rows,
        title="Собственные векторы x_i^Кр",
        aligns=["c"] + ["r"] * n,
        separators={1},
    )

    res_vecs = []
    nr_kr_list = []
    diff_list = []
    for i in range(n):
        r_kr, nr_kr = eigen_residual(B, vecs_kr[i], lambdas[i])
        diff_vec = norm_inf([vecs_kr[i][j] - vecs_jac[i][j] for j in range(n)])
        res_vecs.append(r_kr)
        nr_kr_list.append(nr_kr)
        diff_list.append(diff_vec)

    res_rows = []
    for row in range(n):
        res_rows.append([f"r_(i,{row + 1})^Кр"] + [f"{res_vecs[col][row]:+.4e}" for col in range(n)])
    res_rows.append(["‖r_i^Кр‖_I"] + [f"{val:.4e}" for val in nr_kr_list])
    res_rows.append(["‖x_i^Кр - x_i^вр‖_I"] + [f"{val:.4e}" for val in diff_list])

    print_table(
        headers,
        res_rows,
        title="Векторы невязок r_i^Кр и сравнение с методом вращений",
        aligns=["c"] + ["r"] * n,
        separators={5},
    )


if __name__ == "__main__":
    main()
