from copy import deepcopy

from tabulate import tabulate


def create_augmented_matrix(A: list[list[float]], b: list[float]) -> list[list[float]]:
    """
    Только объединение: создает глубокую копию строк и приклеивает вектор b.
    Не изменяет исходные списки A и b.
    """
    # Защищаемся от разницы в длинах списков, которая возникает
    # из-за специфичных срезов A[1:][1:] и b[1:] в рекурсии
    rows_count = min(len(A), len(b))

    # Делаем независимую копию строк матрицы A
    Ab = [row[:] for row in A[:rows_count]]

    # Добавляем соответствующие элементы b в конец каждой строки
    for i in range(rows_count):
        Ab[i].append(b[i])

    return Ab


def print_augmented_matrix(Ab: list[list[float]], title: str | None = None):
    """
    Только печать: динамически генерирует заголовки и выводит таблицу через tabulate.
    """
    if not Ab or not Ab[0]:
        return

    if title:
        print(title)

    # Динамически вычисляем количество колонок
    cols = len(Ab[0])

    # Генерируем заголовки: x1, x2 ... до предпоследнего, последний - b
    headers = [f"x{i+1}" for i in range(cols - 1)] + ["b"]

    # Форматируем числа до 4 знаков после запятой
    formatted_Ab = [[f"{val:.4f}" for val in row] for row in Ab]

    # Печатаем с помощью библиотеки tabulate (двойная рамка, выравнивание по правому краю)
    print(
        tabulate(
            formatted_Ab, headers=headers, tablefmt="double_grid", stralign="right"
        )
    )
    print()  # Пустая строка для отделения шагов друг от друга


def unite_and_print(A: list[list[float]], b: list[float]):
    """
    Функция-обертка для вызова внутри gewsd.
    """
    Ab = create_augmented_matrix(A, b)
    print_augmented_matrix(Ab, title=f"--- Шаг рекурсии (строк: {len(Ab)}) ---")


# ========= Твоя функция без изменений =========
def gewsd(A: list[list[float]], b: list[float], find_inverse: bool = True):
    n = len(A)

    # Если нужно найти обратную матрицу, приклеиваем к A единичную матрицу E
    if find_inverse:
        for i in range(n):
            A[i].extend([1.0 if i == j else 0.0 for j in range(n)])

    # Теперь количество колонок в A: n (если без обратной) или 2*n (если с обратной)
    cols = len(A[0])

    det_A = 1.0

    # ================= ПРЯМОЙ ХОД =================
    for step in range(n):
        leader = A[step][step]
        det_A *= leader  # Накапливаем определитель

        # Делим строку матрицы A (включая приклеенную E) на ведущий элемент
        for j in range(step, cols):
            A[step][j] /= leader

        # Параллельно делим элемент вектора b
        b[step] /= leader

        # Зануляем элементы под диагональю
        for s in range(step + 1, n):
            factor = A[s][step]
            for j in range(step, cols):
                A[s][j] -= factor * A[step][j]
            b[s] -= factor * b[step]

        unite_and_print(A, b)

    # ================= ОБРАТНЫЙ ХОД =================
    # 1. Находим вектор решения x (из вектора b)
    solution = [0.0] * n
    for step in range(n - 1, -1, -1):
        solution[step] = b[step]
        for i in range(step + 1, n):
            solution[step] -= A[step][i] * solution[i]

    # Если обратная матрица не нужна, возвращаем только решение и определитель
    if not find_inverse:
        return solution, det_A

    # 2. Находим обратную матрицу A^{-1} (из правой половины матрицы A)
    inv_A = [[0.0] * n for _ in range(n)]

    # Проходим по столбцам, где раньше была единичная матрица E
    for col_idx in range(n, 2 * n):
        actual_col = col_idx - n  # Индекс столбца для готовой обратной матрицы

        for step in range(n - 1, -1, -1):
            inv_A[step][actual_col] = A[step][col_idx]
            for i in range(step + 1, n):
                inv_A[step][actual_col] -= A[step][i] * inv_A[i][actual_col]

    return solution, inv_A, det_A


# ===============================================


def find_residual_vector(
    A: list[list[float]], b: list[float], solution: list[float]
) -> list[float]:
    n = len(A)

    r = []

    for i in range(n):
        rowsum = sum(A[i][j] * solution[j] for j in range(n))
        r.append(rowsum - b[i])
    return r


def main():
    A_orig = [
        [0.7277, -0.0958, 0.0192, 0.0383, 0.1341],
        [0.0996, 1.1394, 0.0000, -0.0766, 0.0766],
        [0.0575, 0.0000, 0.9154, -0.2681, 0.1532],
        [-0.1149, 0.2413, 0.0000, 0.9001, -0.0383],
        [0.4788, 0.0000, 0.1724, 0.0192, 1.0724],
    ]
    b_orig = [1.4363, -1.6431, 6.0514, -3.4508, 5.5727]

    A = deepcopy(A_orig)
    b = list(b_orig)

    # Печать исходной матрицы до начала рекурсии
    initial_Ab = create_augmented_matrix(A, b)
    print_augmented_matrix(initial_Ab, title="Исходная расширенная матрица [A|b]:")

    solution, inv_A, det_a = gewsd(A, b)

    r = find_residual_vector(A_orig, b_orig, solution)
    print("============= НЕВЯЗКА =============")
    print(*r)


if __name__ == "__main__":
    main()
