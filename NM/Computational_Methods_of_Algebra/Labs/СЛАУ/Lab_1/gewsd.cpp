#include <algorithm>
#include <cmath>
#include <iomanip>
#include <ios>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;

using Matrix = vector<vector<double>>;
using Vector = vector<double>;

struct GewsdResult {
  Matrix X;
  double det_A;
};

struct MatrixAnalysis {
  double norm_A;
  double norm_inv_A;
  double cond_A;
};

GewsdResult gewsd(const Matrix &A, const Matrix &B, double eps = 1e-12) {
  int n = A.size();
  int m = B[0].size();

  Matrix aug(n, vector<double>(n + m));
  for (int i = 0; i < n; ++i) {
    for (int j = 0; j < n; ++j)
      aug[i][j] = A[i][j];
    for (int j = 0; j < m; ++j)
      aug[i][n + j] = B[i][j];
  }

  int cols = n + m;
  double det_A = 1.0;

  for (int step = 0; step < n; ++step) {
    double leader = aug[step][step];
    if (abs(leader) < eps) {
      throw runtime_error("Нулевой ведущий элемент на шаге " + to_string(step) +
                          ": схема единственного деления неприменима "
                          "без перестановки строк.");
    }
    det_A *= leader;

    for (int j = step; j < cols; ++j) {
      aug[step][j] /= leader;
    }

    for (int s = step + 1; s < n; ++s) {
      double factor = aug[s][step];
      for (int j = step; j < cols; ++j) {
        aug[s][j] -= factor * aug[step][j];
      }
    }
  }

  Matrix X(n, vector<double>(m, 0.0));

  for (int col_idx = 0; col_idx < m; ++col_idx) {
    int actual_col_in_aug = n + col_idx;

    for (int step = n - 1; step >= 0; --step) {
      X[step][col_idx] = aug[step][actual_col_in_aug];
      for (int i = step + 1; i < n; ++i) {
        X[step][col_idx] -= aug[step][i] * X[i][col_idx];
      }
    }
  }

  return {X, det_A};
}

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

void extract_solution(const GewsdResult &result, int n, Vector &solution,
                      Matrix &inv_A) {
  solution.assign(n, 0.0);
  inv_A.assign(n, vector<double>(n, 0.0));
  for (int i = 0; i < n; ++i) {
    solution[i] = result.X[i][0];
    for (int j = 0; j < n; ++j) {
      inv_A[i][j] = result.X[i][j + 1];
    }
  }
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
  Matrix A_orig = {{0.7277, -0.0958, 0.0192, 0.0383, 0.1341},
                   {0.0996, 1.1394, 0.0000, -0.0766, 0.0766},
                   {0.0575, 0.0000, 0.9154, -0.2681, 0.1532},
                   {-0.1149, 0.2413, 0.0000, 0.9001, -0.0383},
                   {0.4788, 0.0000, 0.1724, 0.0192, 1.0724}};
  Vector b_orig = {1.4363, -1.6431, 6.0514, -3.4508, 5.5727};

  Matrix B_orig;

  int n = A_orig.size();
  B_orig.assign(n, vector<double>(n + 1, 0.0));
  for (int i = 0; i < n; ++i) {
    B_orig[i][0] = b_orig[i];
    B_orig[i][i + 1] = 1.0;
  }

  GewsdResult result;
  try {
    result = gewsd(A_orig, B_orig);
  } catch (const exception &e) {
    cerr << "Ошибка: " << e.what() << "\n";
    return 1;
  }

  Vector solution;
  Matrix inv_A;
  extract_solution(result, A_orig.size(), solution, inv_A);

  print_report(A_orig, b_orig, solution, inv_A, result.det_A);

  return 0;
}
