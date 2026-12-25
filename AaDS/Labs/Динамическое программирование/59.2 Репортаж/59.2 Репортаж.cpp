#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>

using namespace std;
namespace bound {
    int lower_bound(const vector<int>& array, const int& target) {
        int l = 0, r = array.size();
        while (l < r) {
            int mid = l + (r - l) / 2;
            if (array[mid] >= target)
                r = mid;
            else
                l = mid + 1;
        }
        return l;
    }
}

void lis(const vector<int>& array, vector<int>& dp, vector<int>& prev) {
    int n = array.size();
    vector<int> tail;
    vector<int> pos;        //Место конца LIS в исходном массиве

    for (int i = 0; i < n; i++) {
        int idx = bound::lower_bound(tail, array[i]);

        if (idx == tail.size()) {
            tail.push_back(array[i]);
            pos.push_back(i);
        }
        else {
            tail[idx] = array[i];       //Если не можем вставить в конец, впихиваем в массив перспективных последовательностей
            pos[idx] = i;               //Индекс также меняем
        }

        if (idx > 0)                    
            prev[i] = pos[idx - 1];     
        dp[i] = idx + 1;
    }
}

void lds(const vector<int>& array, vector<int>& dp, vector<int>& next) {
    int n = array.size();
    vector<int> reversed_array(array.rbegin(), array.rend());

    lis(reversed_array, dp, next);

    reverse(dp.begin(), dp.end());

    vector<int> new_next(n, -1);
    for (int i = 0; i < n; ++i) {
        if (next[n - 1 - i] != -1) {
            new_next[i] = n - 1 - next[n - 1 - i];
        }
    }
    next = new_next;
}

pair<int, vector<int>> lms(vector<int>& array) {
	int n = array.size();
    vector<int> dp_lis(n, 1), lis_prev(n, -1); lis(array, dp_lis, lis_prev);
	vector<int> dp_lds(n, 1), lds_next(n, -1); lds(array, dp_lds, lds_next);

    for (int i = 0; i < n; ++i)
        cout << "i = " << i << " LIS = " << dp_lis[i] << " LDS = " << dp_lds[i] << endl;

	int max_k = 0, k_index = -1;
	for (int i = 0; i < n; i++) {
		int current_k = min(dp_lis[i], dp_lds[i]) - 1;
		if (current_k > max_k || (current_k == max_k && i > k_index)) {
			max_k = current_k;
			k_index = i;
		}
	}

	if (k_index == -1) return make_pair(max_k, vector<int>(1, 0));

	vector<int> increasingPart;
	for (int i = k_index; i != -1; i = lis_prev[i]) increasingPart.push_back(i);
	while (increasingPart.size() > max_k + 1) increasingPart.pop_back();
	reverse(increasingPart.begin(), increasingPart.end());


	vector<int> decreasingPart;
	for (int i = k_index; i != -1; i = lds_next[i]) decreasingPart.push_back(i);
	while (decreasingPart.size() > max_k + 1) decreasingPart.pop_back();

	vector<int> result = increasingPart;
	result.insert(result.end(), decreasingPart.begin() + 1, decreasingPart.end());

	return make_pair(max_k, result);
}

int main() {
	ifstream fin("report.in");
	if (!fin.is_open()) cerr << "Error opening report.in file";
	int size;
	fin >> size;
	vector<int> array(size, -1);
	for (int i = 0; i < size; i++) fin >> array[i];


	auto answer = lms(array);


	ofstream fout("report.out");
	if (!fout.is_open()) cerr << "Error opening report.out file";
	fout << answer.first << '\n';
	for (int i = 0; i < answer.second.size(); i++) {
		fout << answer.second[i] + 1;
		if (i + 1 != answer.second.size()) {
			fout << ' ';
		}
	}
	return 0;
}