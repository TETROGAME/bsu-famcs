#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;
int threemin(const int& a, const int& b, const int& c) {
	int min = a;
	if (b < min) min = b;
	if (c < min) min = c;
	return min;
}
int recursion(string& A, string& B, const int& x, const int& y, const int& z, vector<vector<int>>& dp, const int& i, const int& j) {
	if (j == 0) return i * x;
	if (i == 0) return j * y;
	if (dp[i][j] != -1) return dp[i][j];
	dp[i][j] = threemin(
		recursion(A, B, x, y, z, dp, i, j - 1) + y,
		recursion(A, B, x, y, z, dp, i - 1, j) + x,
		recursion(A, B, x, y, z, dp, i - 1, j - 1) + (A[i - 1] != B[j - 1] ? z : 0));
	return dp[i][j];
}
int transformLine(string& A, string& B, const int& x, const int& y, const int& z) {
	const int a = A.length();
	const int b = B.length();
	vector<vector<int>> dp(a + 1, vector<int>(b + 1, -1));
	return recursion(A, B, x, y, z, dp, a, b);
}
int main() {
	ifstream fin("in.txt");
	if (!fin.is_open()) cerr << "Error opening in.txt file";
	int x, y, z;
	fin >> x >> y >> z;
	string A, B;
	fin >> A >> B;
	cout << x << ' ' << y << ' ' << z << ' ' << A << ' ' << B << '\n';
	ofstream fout("out.txt");
	if (!fout.is_open()) cerr << "Error opening out.txt file";
	int ans = transformLine(A, B, x, y, z);
	fout << ans;
	cout << ans;
	return 0;
}