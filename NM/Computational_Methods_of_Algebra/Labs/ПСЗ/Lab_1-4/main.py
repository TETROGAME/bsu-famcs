import math
import danilevsky
import jacobi_rotations
import krylov
import power_method
from danilevsky import (
    A_ORIG,
    build_symmetric_matrix,
    det_gauss,
    eval_char_poly,
    print_section,
    print_table,
)
from jacobi_rotations import eigen_residual, norm_inf


def main():
    danilevsky.main()
    jacobi_rotations.main()
    krylov.main()
    power_method.main()

    eps = 1e-5
    B = build_symmetric_matrix(A_ORIG)
    n = len(B)
    p, _ = danilevsky.danilevsky(B)
    det_B = det_gauss(A_ORIG) ** 2
    lambdas, vecs_jac, unit_jac, iters_jac, _ = jacobi_rotations.jacobi_rotations(B, eps=eps)
    vecs_kr = krylov.krylov_eigenvectors(B, lambdas, p)
    lam_max, vec_max, iters_pow, _, _ = power_method.power_method_max(B, eps=eps)

    idx_max = max(range(n), key=lambda i: lambdas[i])
    lam_second = max(val for i, val in enumerate(lambdas) if i != idx_max)
    q_jac_t2 = 1.0 - 2.0 / (n * (n - 1))
    q_jac_t = math.sqrt(q_jac_t2)
    q_pow_x = lam_second / lambdas[idx_max]
    q_pow_lam = q_pow_x ** 2

    print_section("5. ИТОГОВАЯ СВОДКА")

    res_rows = []
    nr_jac_all, nr_raw_all, nr_kr_all = [], [], []
    for i in range(n):
        phi_i = eval_char_poly(p, lambdas[i])
        _, nr_j = eigen_residual(B, vecs_jac[i], lambdas[i])
        _, nr_r = eigen_residual(B, unit_jac[i], lambdas[i])
        _, nr_k = eigen_residual(B, vecs_kr[i], lambdas[i])
        dx = norm_inf([vecs_kr[i][j] - vecs_jac[i][j] for j in range(n)])
        nr_jac_all.append(nr_j)
        nr_raw_all.append(nr_r)
        nr_kr_all.append(nr_k)
        res_rows.append([
            str(i + 1),
            f"{lambdas[i]:.10f}",
            f"{phi_i:+.4e}",
            f"{nr_j:.4e}",
            f"{nr_r:.4e}",
            f"{nr_k:.4e}",
            f"{dx:.4e}",
        ])

    phi_max = eval_char_poly(p, lam_max)
    _, nr_max = eigen_residual(B, vec_max, lam_max)
    res_rows.append([
        "max",
        f"{lam_max:.10f}",
        f"{phi_max:+.4e}",
        "—",
        "—",
        "—",
        f"{nr_max:.4e}",
    ])

    print_table(
        ["№", "λ_i", "φ_i", "‖r_i^вр‖_I", "‖r_i^б/н‖_I", "‖r_i^Кр‖_I", "‖dx‖_I / ‖r_max‖"],
        res_rows,
        title="Сводная таблица невязок",
        aligns=["c", "r", "r", "r", "r", "r", "r"],
        separators={n},
    )

    cmp_rows = [
        [
            "Данилевского (п. 1)",
            "Прямой",
            "4 шага",
            f"след: {abs(p[0] - sum(B[i][i] for i in range(n))):.2e}; p_5: {abs(p[-1] - det_B):.2e}",
            "—",
        ],
        [
            "Вращений (п. 2)",
            "Итерац.",
            str(iters_jac),
            f"{min(nr_jac_all):.2e}..{max(nr_jac_all):.2e} (б/н ≤ {max(nr_raw_all):.2e})",
            f"{q_jac_t2:.2f} (t²), {q_jac_t:.4f} (√t²)",
        ],
        [
            "Крылова (п. 3)",
            "Прямой",
            "—",
            f"{min(nr_kr_all):.2e}..{max(nr_kr_all):.2e}",
            "—",
        ],
        [
            "Степенной (п. 4)",
            "Итерац.",
            str(iters_pow),
            f"{nr_max:.4e}",
            f"{q_pow_x:.4f} (x), {q_pow_lam:.4f} (λ)",
        ],
    ]
    print_table(
        ["Метод", "Тип", "Шаги", "Невязки / контроль", "Теорет. q"],
        cmp_rows,
        title="Сравнение методов",
        aligns=["l", "c", "c", "r", "r"],
    )


if __name__ == "__main__":
    main()
