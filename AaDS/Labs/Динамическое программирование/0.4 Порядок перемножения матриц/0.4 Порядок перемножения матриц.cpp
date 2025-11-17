#include <fstream>
#include <iostream>
#include <vector>
using namespace std;

int recursion(vector<vector<int>>& dp, vector<int>& matrices, const int& i, const int& j) {
	if (i == j) return 0;
	if (dp[i][j] != -1) return dp[i][j];
	int min = INT_MAX;
	for (int k = i; k < j; k++) {
		int cost = recursion(dp, matrices, i, k)
			+ recursion(dp, matrices, k + 1, j)
			+ matrices[i - 1] * matrices[k] * matrices[j];
		if (cost < min) min = cost;
	}
	dp[i][j] = min;
	return dp[i][j];
}
int findOperations(vector<int>& matrices) {
	int n = matrices.size() - 1;
	vector<vector<int>> dp(n + 1, vector<int>(n + 1, -1));
	return recursion(dp, matrices, 1, n);
}
int main() {
	ifstream fin("input.txt");
	if (!fin.is_open()) { cerr << "Error opening input.txt"; }
	int size;
	fin >> size;
	vector<int> matrices;
	int n, m;
	fin >> n >> m;
	matrices.push_back(n);
	matrices.push_back(m);

	while (fin >> n >> m) {
		matrices.push_back(m);
	}


	ofstream fout("output.txt");
	if (!fin.is_open()) { cerr << "Error opening output.txt"; }
	fout << findOperations(matrices);
	return 0;
}