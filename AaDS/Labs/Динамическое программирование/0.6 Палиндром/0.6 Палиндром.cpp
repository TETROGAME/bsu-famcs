#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;

pair<int, string> palindrome(string& line) {
	int inputLength = line.length();
	vector<vector<int>> dp(inputLength, vector<int>(inputLength, 0));
	for (int i = 0; i < inputLength; i++) { dp[i][i] = 1; }
	int l = 0, r = inputLength - 1;

	for (int length = 2; length < inputLength + 1; length++) {
		for (int l = 0; l < inputLength - length + 1; l++) {
			r = l + length - 1;
			if (line[l] == line[r]) {
				if (length == 2) {
					dp[l][r] = 2;
				}
				else { dp[l][r] = dp[l + 1][r - 1] + 2; }
			}
			else {
				dp[l][r] = max(dp[l + 1][r], dp[l][r - 1]);
			}
		}
	}


	string left_part = "", right_part = "";
	l = 0, r = inputLength - 1;
	while (l <= r) {
		if (line[l] == line[r]) {
			if (l == r) {
				left_part += line[l];
			}
			else {
				left_part += line[l];
				right_part += line[r];
			}
			l++; r--;
		}
		else if (dp[l + 1][r] >= dp[l][r - 1]) {
			l++;
		}
		else {
			r--;
		}
	}
	reverse(right_part.begin(), right_part.end());
	return { dp[0][inputLength - 1], left_part + right_part };
}
int main() {
	string line;
	ifstream fin("input.txt");
	if (!fin.is_open()) { cerr << "Error opening input.txt"; return 1; }
	fin >> line;
	auto answer = palindrome(line);
	ofstream fout("output.txt");
	if (!fout.is_open()) { cerr << "Error opening output.txt"; return 1; }
	fout << answer.first << '\n' << answer.second;
	return 0;
}