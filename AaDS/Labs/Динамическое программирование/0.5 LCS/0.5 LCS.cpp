#include <iostream>
#include <vector>
using namespace std;
struct answer {
	vector<int> first_ind;
	vector<int> second_ind;
	int k;
	answer() {
		this->k = 0;
		this->first_ind = vector<int>();
		this->second_ind = vector<int>();
	}
	answer(int k, vector<int> arr1, vector<int> arr2) {
		this->k = k;
		this->first_ind = arr1;
		this->second_ind = arr2;
	}
};
ostream& operator<<(ostream& out, const answer& obj) {
	out << obj.k << '\n';

	for (int i = 0; i < obj.first_ind.size(); ++i) {
		out << obj.first_ind[i];
		if (i + 1 < obj.first_ind.size()) out << ' ';
	}
	out << '\n';

	for (int i = 0; i < obj.second_ind.size(); ++i) {
		out << obj.second_ind[i];
		if (i + 1 < obj.second_ind.size()) out << ' ';
	}
	out << '\n';

	return out;
}


answer lcs(vector<int>& array1, vector<int>& array2) {
	int n = array1.size();
	vector<vector<int>> dp(n + 1, vector<int>(n + 1, 0));
	for (int i = 1; i <= n; i++) {
		for (int j = 1; j <= n; j++) {
			if (array1[i - 1] == array2[j - 1]) {
				dp[i][j] = dp[i - 1][j - 1] + 1;
			}
			else {
				dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
			}
		}
	}

	vector<int> index1;
	vector<int> index2;
	int i = n, j = n;
	while (i > 0 && j > 0) {
		if (array1[i - 1] == array2[j - 1]) {
			index1.push_back(i - 1);
			index2.push_back(j - 1);
			i--; 
			j--;
		}
		else if (dp[i - 1][j] < dp[i][j - 1]) {	j--; }
		else { i--; }
	}

	reverse(index1.begin(), index1.end());
	reverse(index2.begin(), index2.end());
	return answer(dp[n][n], index1, index2);
}
int main() {
	int n;
	cin >> n;
	vector<int> array1;
	int temp;
	for (int i = 0; i < n; i++) {
		cin >> temp;
		array1.push_back(temp);
	}
	vector<int> array2;
	for (int i = 0; i < n; i++) {
		cin >> temp;
		array2.push_back(temp);
	}
	cout << lcs(array1, array2);
	return 0;
}