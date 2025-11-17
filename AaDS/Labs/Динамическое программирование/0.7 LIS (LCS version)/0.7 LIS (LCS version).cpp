#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int lis(vector<int>& array) {
	int n = array.size();
	vector<int> sorted(array);
	sort(sorted.begin(), sorted.end());
	
	vector<vector<int>> dp(n + 1, vector<int>(n + 1, 0));
	for (int i = 1; i <= n; i++) {
		for (int j = 1; j <= n; j++) {
			if (array[i - 1] == sorted[j - 1]) {
				dp[i][j] = dp[i - 1][j - 1] + 1;
			}
			else {
				dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
			}
		}
	}
	return dp[n][n];
}
int main() {
	const string input_filename = "input.txt";
	const string output_filename = "output.txt";
	ifstream fin(input_filename);
	if (!fin.is_open()) {
		std::cerr << "Error opening \"" << input_filename << "\" file";
		return 1;
	}
	int n;
	fin >> n;
	vector<int> array;
	array.reserve(n);
	int value;
	while (fin >> value) {
		array.push_back(value);
	}
	ofstream fout(output_filename);
	if (!fout.is_open()) {
		std::cerr << "Error opening \"" << output_filename << "\" file";
		return 1;
	}

	fout << lis(array);
	return 0;
}