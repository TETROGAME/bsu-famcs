#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
string restoreAnswerRecursively(const string& line, vector<vector<int>>& dp, const int& l, const int&r, const bool& getMin) {
	if (l > r) return "";
	if (l == r) return string(1, line[l]);

	if (line[l] == line[r]) {
		string middle = restoreAnswerRecursively(line, dp, l + 1, r - 1, getMin);
		return line[l] + middle + line[r];
	}

	if (dp[l + 1][r] > dp[l][r - 1])
		return restoreAnswerRecursively(line, dp, l + 1, r, getMin);
	else if (dp[l + 1][r] < dp[l][r - 1])
		return restoreAnswerRecursively(line, dp, l, r - 1, getMin);
	else {
		string leftChoice = restoreAnswerRecursively(line, dp, l + 1, r, getMin);
		string rightChoice = restoreAnswerRecursively(line, dp, l, r - 1, getMin);
		return getMin ? min(leftChoice, rightChoice) : max(leftChoice, rightChoice);
	}
}
pair<string, string> palindrome(string& line) {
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


	/*for (char l : line) { cout << l << ' '; }
	cout << '\n';
	for (int i = 0; i < dp.size(); i++) {
		for (int j = 0; j < dp[i].size(); j++) {
			cout << dp[i][j] << ' ';
		}
		cout << line[i];
		cout << '\n';
	}*/
	
	return make_pair(restoreAnswerRecursively(line, dp, 0, inputLength - 1, true),
					 restoreAnswerRecursively(line, dp, 0, inputLength - 1, false));
}
int main() {
	string line;
	cin >> line;
	auto answer = palindrome(line);
	cout << answer.first << '\n' << answer.second;
	return 0;
}