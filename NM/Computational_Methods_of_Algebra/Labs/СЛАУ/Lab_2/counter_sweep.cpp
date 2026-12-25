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

// Определитель трехдиагональной матрицы (рекуррентная формула)
double compute_tridiagonal_det(const Matrix &A) {
  int n = A.size();
  if (n == 0)
    return 0.0;
  if (n == 1)
    return A[0][0];
  Vector D(n + 1, 0.0);
  D[0] = 1.0;
  D[1] = A[0][0];
  for (int i = 1; i < n; ++i) {
    D[i + 1] = A[i][i] * D[i] - A[i][i - 1] * A[i - 1][i] * D[i - 1];
  }
  return D[n];
}

// Метод встречной прогонки (исправленный)
CounterSweepResult counter_sweep(const Matrix &A, const Vector &b,
                                 int m_meet = -1, double eps = 1e-12) {
  int n = A.size();
  if (n == 0 || b.size() != static_cast<size_t>(n)) {
    throw invalid_argument("Некорректная размерность матрицы или вектора.");
  }
  for (const auto &row : A) {
    if (row.size() != static_cast<size_t>(n)) {
      throw invalid_argument("Матрица должна быть квадратной.");
    }
  }

  Vector d(n), a(n, 0.0), c(n, 0.0);
  for (int i = 0; i < n; ++i) {
    d[i] = A[i][i];
    if (i > 0)
      a[i] = A[i][i - 1];
    if (i < n - 1)
      c[i] = A[i][i + 1];
  }

  if (n == 1) {
    if (abs(A[0][0]) < eps) {
      throw runtime_error("Деление на ноль: вырожденная матрица 1x1.");
    }
    return {{b[0] / A[0][0]}, {0.0, 0.0}, {0.0, 0.0}, {0.0}, {0.0}, 0};
  }

  // Узел стыковки m должен лежать в диапазоне 0..n-2, иначе правая прогонка
  // не содержит ни одного уравнения и обращается к xi[n] за границей массива
  int m = m_meet;
  if (m < 0 || m > n - 2) {
    m = min(n / 2, n - 2);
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

// Печать матрицы
void print_matrix(const string &title, const Matrix &M) {
  cout << "\n============= " << title << " =============" << "\n";
  for (const auto &row : M) {
    for (double val : row) {
      cout << setw(14) << fixed << setprecision(6) << val;
    }
    cout << "\n";
  }
}

// Проверка условий теоремы о корректности прогонки (диагональное
// преобладание): |d_i| >= |a_i| + |c_i| для всех i, причем хотя бы в одной
// строке неравенство строгое; поддиагональные и наддиагональные элементы
// отличны от нуля.
bool check_diagonal_dominance(const Matrix &A) {
  int n = A.size();
  bool all_ok = true, any_strict = false, off_nonzero = true;
  cout << "\n====== ПРОВЕРКА ДИАГОНАЛЬНОГО ПРЕОБЛАДАНИЯ ======" << "\n";
  cout << setw(4) << "i" << setw(14) << "|d_i|" << setw(18) << "|a_i|+|c_i|"
       << setw(14) << "d-(a+c)" << "\n";
  for (int i = 0; i < n; ++i) {
    double di = abs(A[i][i]);
    double ai = (i > 0) ? abs(A[i][i - 1]) : 0.0;
    double ci = (i < n - 1) ? abs(A[i][i + 1]) : 0.0;
    if ((i > 0 && ai == 0.0) || (i < n - 1 && ci == 0.0)) {
      off_nonzero = false;
    }
    double diff = di - (ai + ci);
    if (diff < 0.0) {
      all_ok = false;
    }
    if (diff > 0.0) {
      any_strict = true;
    }
    cout << setw(4) << i + 1 << setw(14) << fixed << setprecision(6) << di
         << setw(18) << ai + ci << setw(14) << diff << "\n";
  }
  bool ok = all_ok && any_strict && off_nonzero;
  cout << "Нестрогое преобладание во всех строках: " << (all_ok ? "да" : "нет")
       << "\n";
  cout << "Строгое преобладание хотя бы в одной строке: "
       << (any_strict ? "да" : "нет") << "\n";
  cout << "Внедиагональные элементы ленты ненулевые: "
       << (off_nonzero ? "да" : "нет") << "\n";
  cout << "Условия теоремы выполнены: " << (ok ? "да" : "нет") << "\n";
  return ok;
}

// Печать прогоночных коэффициентов
void print_sweep_coefficients(const CounterSweepResult &r) {
  int n = r.x.size();
  cout << "\n====== ПРОГОНОЧНЫЕ КОЭФФИЦИЕНТЫ (узел стыковки m = " << r.m + 1
       << ") ======" << "\n";
  cout << "Левая прогонка: x_i = alpha_{i+1} * x_{i+1} + beta_{i+1}\n";
  for (int i = 1; i <= r.m + 1; ++i) {
    cout << "  alpha_" << i + 1 << " = " << setw(12) << fixed << setprecision(6)
         << r.alpha[i] << ",  beta_" << i + 1 << " = " << setw(12) << r.beta[i]
         << "\n";
  }
  cout << "Правая прогонка: x_i = xi_i * x_{i-1} + eta_i\n";
  for (int i = r.m + 1; i < n; ++i) {
    cout << "  xi_" << i + 1 << " = " << setw(12) << fixed << setprecision(6)
         << r.xi[i] << ",  eta_" << i + 1 << " = " << setw(12) << r.eta[i]
         << "\n";
  }
}

int main() {
  // Трехдиагональная матрица и вектор свободных членов
  Matrix A = {{0.8734, -0.1247, 0.0000, 0.0000, 0.0000},
              {0.0962, 1.0516, -0.2085, 0.0000, 0.0000},
              {0.0000, 0.1813, 0.9347, -0.0759, 0.0000},
              {0.0000, 0.0000, -0.1328, 0.8921, 0.0674},
              {0.0000, 0.0000, 0.0000, 0.2156, 1.1203}};
  Vector b = {1.1228, -3.0495, 4.5386, -3.0707, 3.8344};

  int n = A.size();

  try {
    // 1. Проверка условий теоремы (диагональное преобладание)
    print_matrix("МАТРИЦА A", A);
    check_diagonal_dominance(A);

    // 2. Решение системы методом встречной прогонки
    CounterSweepResult result = counter_sweep(A, b);
    Vector solution = result.x;
    print_sweep_coefficients(result);

    // 3. Обратная матрица: n запусков прогонки для столбцов единичной матрицы
    Matrix inv_A(n, vector<double>(n, 0.0));
    for (int i = 0; i < n; ++i) {
      Vector e(n, 0.0);
      e[i] = 1.0;
      CounterSweepResult col_result = counter_sweep(A, e);
      for (int j = 0; j < n; ++j) {
        inv_A[j][i] = col_result.x[j];
      }
    }

    // 4. Определитель по рекуррентной формуле для трехдиагональной матрицы
    double det_A = compute_tridiagonal_det(A);

    // 5. Отчет: решение, определитель, обратная матрица, невязки,
    // обусловленность
    cout << "\n";
    print_report(A, b, solution, inv_A, det_A);

  } catch (const exception &e) {
    cerr << "Ошибка: " << e.what() << "\n";
    return 1;
  }

  return 0;
}
