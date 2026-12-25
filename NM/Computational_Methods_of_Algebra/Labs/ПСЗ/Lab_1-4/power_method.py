from danilevsky import (
    A_ORIG,
    build_symmetric_matrix,
    danilevsky,
    eval_char_poly,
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
from krylov import krylov_eigenvectors


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def power_method_max(B, eps=1e-5, z0=None, max_iter=10000):
    n = len(B)
    z = [1.0] * n if z0 is None else z0[:]
    lam_prev = 0.0
    lam_cur = 0.0
    diff_lam, diff_vec = None, None

    for it in range(1, max_iter + 1):
        y = mat_vec(B, z)
        lam_cur = dot(y, z) / dot(z, z)
        z_next = normalize_last_coord(y)

        diff_lam = abs(lam_cur - lam_prev) if it > 1 else None
        diff_vec = norm_inf([z_next[i] - z[i] for i in range(n)])

        z = z_next
        lam_prev = lam_cur
        # and diff_vec < eps
        if it > 1 and diff_lam < eps:
            return lam_cur, z, it, diff_lam, diff_vec

    return lam_cur, z, max_iter, diff_lam, diff_vec


def main():
    B = build_symmetric_matrix(A_ORIG)
    n = len(B)
    p, _ = danilevsky(B)
    lambdas_jac, vecs_jac, _, _, _ = jacobi_rotations(B, eps=1e-5)
    vecs_kr = krylov_eigenvectors(B, lambdas_jac, p)

    idx_max = max(range(n), key=lambda i: lambdas_jac[i])
    lam_max_jac = lambdas_jac[idx_max]
    vec_max_jac = vecs_jac[idx_max]
    vec_max_kr = vecs_kr[idx_max]
    lam_second = max(val for i, val in enumerate(lambdas_jac) if i != idx_max)

    lam_max, vec_max, iters, diff_lam, diff_vec = power_method_max(B, eps=1e-5)
    phi_max = eval_char_poly(p, lam_max)
    r_max, nr_max = eigen_residual(B, vec_max, lam_max)
    q_vec = lam_second / lam_max_jac
    q_lam = q_vec**2

    print_section("4. СТЕПЕННОЙ МЕТОД (MAX СОБСТВЕННОЕ ЗНАЧЕНИЕ)")

    vec_headers = ["Вектор"] + [f"Коорд. {j + 1}" for j in range(n)]
    vec_rows = [
        ["x_max"] + [f"{val:+.6f}" for val in vec_max],
        ["r_max"] + [f"{val:+.4e}" for val in r_max],
    ]
    print_table(
        vec_headers,
        vec_rows,
        title="Найденный вектор x_max и вектор невязки r_max",
        aligns=["c"] + ["r"] * n,
    )

    summary_rows = [
        ["Число итераций K (ε = 1e-5)", str(iters)],
        ["Разность |λ_max^(K) - λ_max^(K-1)|", f"{diff_lam:.4e}"],
        ["Разность ‖z^(K) - z^(K-1)‖_I", f"{diff_vec:.4e}"],
        ["Максимальное собственное значение λ_max", f"{lam_max:.10f}"],
        ["Невязка многочлена φ_max = P_5(λ_max)", f"{phi_max:+.4e}"],
        ["Норма векторной невязки ‖r_max‖_I", f"{nr_max:.4e}"],
        [
            f"Отклонение |λ_max - λ_{idx_max + 1}^вращ|",
            f"{abs(lam_max - lam_max_jac):.4e}",
        ],
        [
            f"Отклонение ‖x_max - x_{idx_max + 1}^вращ‖_I",
            f"{norm_inf([vec_max[j] - vec_max_jac[j] for j in range(n)]):.4e}",
        ],
        [
            f"Отклонение ‖x_max - x_{idx_max + 1}^Кр‖_I",
            f"{norm_inf([vec_max[j] - vec_max_kr[j] for j in range(n)]):.4e}",
        ],
        ["Знаменатель прогрессии q_степ (вектор)", f"{q_vec:.4f}"],
        ["Знаменатель прогрессии q_степ (λ_max)", f"{q_lam:.4f}"],
    ]
    print_table(
        ["Показатель", "Значение"],
        summary_rows,
        title="Оценка точности, сходимость и сравнение с п. 2 и п. 3",
        aligns=["l", "r"],
        separators={3, 6, 9},
    )


if __name__ == "__main__":
    main()
