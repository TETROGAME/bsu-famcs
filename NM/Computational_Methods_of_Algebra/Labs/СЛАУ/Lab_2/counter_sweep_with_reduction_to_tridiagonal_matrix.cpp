#include <algorithm>
#include <cmath>
#include <iomanip>
#include <ios>
#include <iostream>
#include <stdexcept>
#include <vector>

using namespace std;

using Matrix = vector<vector<double>>;
using Vector = vector<double>;

// Структура результатов метода встречной прогонки
struct CounterSweepResult {
  Vector x;
  Vector alpha;
  Vector beta;
  Vector xi;
  Vector eta;
  int m;
};

// Функция приведения плотной матрицы к двухдиагональному виду (частный случай
// трехдиагонального) Выполняет эквивалентные преобразования строк над матрицей
// A и вектором b Возвращает определитель матрицы A
double reduce_to_tridiagonal(Matrix &A, Vector &b) {
  int n = A.size();
  double det = 1.0;

  // Фаза 1: Приведение к верхнетреугольному виду (Прямой ход Гаусса с выбором
  // главного элемента)
  for (int k = 0; k < n - 1; ++k) {
    int pivot_row = k;
    double max_val = abs(A[k][k]);
    for (int i = k + 1; i < n; ++i) {
      if (abs(A[i][k]) > max_val) {
        max_val = abs(A[i][k]);
        pivot_row = i;
      }
    }

    if (pivot_row != k) {
      swap(A[k], A[pivot_row]);
      swap(b[k], b[pivot_row]);
      det = -det; // Смена знака определителя при перестановке строк
    }

    if (abs(A[k][k]) < 1e-12) {
      return 0.0; // Матрица вырождена
    }

    det *= A[k][k];

    for (int i = k + 1; i < n; ++i) {
      double factor = A[i][k] / A[k][k];
      A[i][k] = 0.0;
      for (int j = k + 1; j < n; ++j) {
        A[i][j] -= factor * A[k][j];
      }
      b[i] -= factor * b[k];
    }
  }
  det *= A[n - 1][n - 1]; // Умножение на последний элемент диагонали

  // Фаза 2: Обнуление элементов выше наддиагонали (Слева направо)
  for (int i = n - 3; i >= 0; --i) {
    for (int j = i + 2; j < n; ++j) {
      if (abs(A[j][j]) < 1e-12)
        continue;
      double factor = A[i][j] / A[j][j];
      A[i][j] = 0.0; // Обнуляем элемент
      for (int k = j + 1; k < n; ++k) {
        A[i][k] -= factor * A[j][k];
      }
      b[i] -= factor * b[j];
    }
  }

  return det;
}

// Метод встречной прогонки (исправленный)
CounterSweepResult counter_sweep(const Matrix &A, const Vector &b,
                                 int m_meet = -1, double eps = 1e-12) {
  int n = A.size();
  if (n == 0 || A.size() != static_cast<size_t>(n) ||
      b.size() != static_cast<size_t>(n)) {
    throw invalid_argument("Некорректная размерность матрицы или вектора.");
  }

  Vector d(n), a(n, 0.0), c(n, 0.0);
  for (int i = 0; i < n; ++i) {
    d[i] = A[i][i];
    if (i > 0)
      a[i] = A[i][i - 1];
    if (i < n - 1)
      c[i] = A[i][i + 1];
  }

  int m = m_meet;
  if (m < 0 || m >= n) {
    m = n / 2;
  }

  Vector alpha(n + 1, 0.0);
  Vector beta(n + 1, 0.0);
  Vector xi(n, 0.0);
  Vector eta(n, 0.0);

  if (abs(d[0]) < eps) {
    throw runtime_error("Деление на ноль в левой прогонке на шаге i = 0.");
  }
  alpha[1] = -c[0] / d[0];
  beta[1] = b[0] / d[0];

  for (int i = 1; i <= m; ++i) {
    double denom = d[i] + a[i] * alpha[i];
    if (abs(denom) < eps) {
      throw runtime_error("Деление на ноль в левой прогонке на шаге i = " +
                          to_string(i));
    }
    alpha[i + 1] = -c[i] / denom;
    beta[i + 1] = (b[i] - a[i] * beta[i]) / denom;
  }

  if (abs(d[n - 1]) < eps) {
    throw runtime_error("Деление на ноль в правой прогонке на шаге i = " +
                        to_string(n - 1));
  }
  xi[n - 1] = -a[n - 1] / d[n - 1];
  eta[n - 1] = b[n - 1] / d[n - 1];

  for (int i = n - 2; i >= m + 1; --i) {
    double denom = d[i] + c[i] * xi[i + 1];
    if (abs(denom) < eps) {
      throw runtime_error("Деление на ноль в правой прогонке на шаге i = " +
                          to_string(i));
    }
    xi[i] = -a[i] / denom;
    eta[i] = (b[i] - c[i] * eta[i + 1]) / denom;
  }

  double denom_m = 1.0 - alpha[m + 1] * xi[m + 1];
  if (abs(denom_m) < eps) {
    throw runtime_error("Знаменатель стыковки равен нулю в узле m = " +
                        to_string(m));
  }

  Vector x(n, 0.0);
  x[m] = (beta[m + 1] + alpha[m + 1] * eta[m + 1]) / denom_m;

  for (int i = m - 1; i >= 0; --i) {
    x[i] = alpha[i + 1] * x[i + 1] + beta[i + 1];
  }
  for (int i = m + 1; i < n; ++i) {
    x[i] = xi[i] * x[i - 1] + eta[i];
  }

  return {x, alpha, beta, xi, eta, m};
}

// =====================================================================
// Структуры и функции анализа и печати из вашего файла gewsd.cpp
// =====================================================================

struct MatrixAnalysis {
  double norm_A;
  double norm_inv_A;
  double cond_A;
};

Vector find_residual_vector(const Matrix &A, const Vector &b,
                            const Vector &solution) {
  int n = A.size();
  Vector r(n);
  for (int i = 0; i < n; ++i) {
    double rowsum = 0.0;
    for (int j = 0; j < n; ++j) {
      rowsum += A[i][j] * solution[j];
    }
    r[i] = rowsum - b[i];
  }
  return r;
}

Matrix find_residual_matrix(const Matrix &A, const Matrix &inv_A) {
  int n = A.size();
  Matrix R(n, vector<double>(n, 0.0));
  for (int i = 0; i < n; ++i) {
    for (int j = 0; j < n; ++j) {
      double sum = 0.0;
      for (int k = 0; k < n; ++k) {
        sum += A[i][k] * inv_A[k][j];
      }
      if (i == j) {
        sum -= 1.0;
      }
      R[i][j] = sum;
    }
  }
  return R;
}

double evaluate_residual_norm_1(const Vector &r) {
  double norm_1 = 0.0;
  for (double val : r) {
    norm_1 = max(norm_1, abs(val));
  }
  return norm_1;
}

double matrix_norm_1(const Matrix &M) {
  double max_sum = 0.0;
  for (const auto &row : M) {
    double current_sum = 0.0;
    for (double val : row) {
      current_sum += abs(val);
    }
    max_sum = max(max_sum, current_sum);
  }
  return max_sum;
}

MatrixAnalysis analyze_matrix(const Matrix &A, const Matrix &inv_A) {
  double norm_A = matrix_norm_1(A);
  double norm_inv_A = matrix_norm_1(inv_A);
  return {norm_A, norm_inv_A, norm_A * norm_inv_A};
}

void print_solution(const Vector &solution) {
  cout << "============= РЕШЕНИЕ =============" << "\n";
  for (size_t i = 0; i < solution.size(); ++i) {
    cout << "x" << i + 1 << " = " << setw(12) << fixed << setprecision(6)
         << solution[i] << "\n";
  }
}

void print_inverse_matrix(const Matrix &inv_A) {
  cout << "\n============= ОБРАТНАЯ МАТРИЦА A^(-1) =============" << "\n";
  for (const auto &row : inv_A) {
    for (double val : row) {
      cout << setw(14) << fixed << setprecision(6) << val;
    }
    cout << "\n";
  }
}

void print_inverse_residual(const Matrix &R, double norm_R) {
  cout << "\n============= НЕВЯЗКА ОБРАТНОЙ МАТРИЦЫ (A * A^(-1) - E) "
          "============="
       << "\n";
  for (const auto &row : R) {
    for (double val : row) {
      cout << setw(14) << scientific << setprecision(4) << val;
    }
    cout << "\n";
  }
  cout << "Кубическая норма невязки обратной матрицы ||R||_1: " << scientific
       << setprecision(2) << norm_R << "\n";
}

void print_residual(const Vector &r, double norm_1) {
  cout << "\n============= НЕВЯЗКА =============" << "\n";
  cout << "Вектор невязки r = Ax - b:\n[";
  for (size_t i = 0; i < r.size(); ++i) {
    cout << scientific << setprecision(2) << r[i]
         << (i < r.size() - 1 ? ", " : "");
  }
  cout << "]\n";
  cout << "Кубическая норма невязки ||r||_1: " << scientific << setprecision(2)
       << norm_1 << "\n";
}

void print_matrix_analysis(const MatrixAnalysis &analysis) {
  cout << "\n========= АНАЛИЗ МАТРИЦЫ =========" << "\n";
  cout << "Кубическая норма матрицы ||A||_1 = " << fixed << setprecision(6)
       << analysis.norm_A << "\n";
  cout << "Кубическая норма обратной ||A^(-1)||_1 = " << fixed
       << setprecision(6) << analysis.norm_inv_A << "\n";
  cout << "Число обусловленности v(A) = " << fixed << setprecision(6)
       << analysis.cond_A << "\n";
}

void print_report(const Matrix &A, const Vector &b, const Vector &solution,
                  const Matrix &inv_A, double det_A) {
  print_solution(solution);
  cout << "\nОпределитель матрицы det(A) = " << fixed << setprecision(6)
       << det_A << "\n";

  print_inverse_matrix(inv_A);

  Matrix R = find_residual_matrix(A, inv_A);
  double norm_R = matrix_norm_1(R);
  print_inverse_residual(R, norm_R);

  Vector r = find_residual_vector(A, b, solution);
  double norm_1 = evaluate_residual_norm_1(r);
  print_residual(r, norm_1);

  print_matrix_analysis(analyze_matrix(A, inv_A));
}

int main() {
  // Исходная плотная матрица и вектор (взяты из gewsd.cpp)
  Matrix A_orig = {{0.7277, -0.0958, 0.0192, 0.0383, 0.1341},
                   {0.0996, 1.1394, 0.0000, -0.0766, 0.0766},
                   {0.0575, 0.0000, 0.9154, -0.2681, 0.1532},
                   {-0.1149, 0.2413, 0.0000, 0.9001, -0.0383},
                   {0.4788, 0.0000, 0.1724, 0.0192, 1.0724}};
  Vector b_orig = {1.4363, -1.6431, 6.0514, -3.4508, 5.5727};

  int n = A_orig.size();

  try {
    // 1. Копируем исходные данные, приводим к трехдиагональному
    // (двухдиагональному) виду и решаем СЛАУ
    Matrix A_temp = A_orig;
    Vector b_temp = b_orig;
    double det_A = reduce_to_tridiagonal(A_temp, b_temp);

    CounterSweepResult result = counter_sweep(A_temp, b_temp);
    Vector solution = result.x;

    // 2. Нахождение обратной матрицы через n запусков метода встречной прогонки
    // Для каждого столбца решаем систему A * x = e_i, предварительно приводя её
    // к трехдиагональному виду
    Matrix inv_A(n, vector<double>(n, 0.0));
    for (int i = 0; i < n; ++i) {
      Matrix A_col = A_orig;
      Vector e(n, 0.0);
      e[i] = 1.0;

      reduce_to_tridiagonal(A_col, e);
      CounterSweepResult col_result = counter_sweep(A_col, e);

      for (int j = 0; j < n; ++j) {
        inv_A[j][i] = col_result.x[j]; // Записываем результаты по столбцам
      }
    }

    // 3. Вывод отчета. В качестве невязки подставляем найденное решение в самую
    // начальную СЛАУ A_orig
    print_report(A_orig, b_orig, solution, inv_A, det_A);

  } catch (const exception &e) {
    cerr << "Ошибка: " << e.what() << "\n";
    return 1;
  }

  return 0;
}
