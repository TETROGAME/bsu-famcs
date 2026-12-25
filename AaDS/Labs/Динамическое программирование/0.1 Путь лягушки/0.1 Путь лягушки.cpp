#include <vector>
#include <iostream>
using namespace std;

pair<int, vector<int>> findOptimalPath(vector<int>& array) {
    int n = array.size();
    vector<long long> dp(n, -1);
    vector<int> prev(n, -1);

    dp[0] = array[0];

    for (int i = 2; i < n; ++i) {
        if (i - 2 >= 0 && dp[i - 2] != -1) {
            if (dp[i - 2] + array[i] > dp[i]) {
                dp[i] = dp[i - 2] + array[i];
                prev[i] = i - 2;
            }
        }
        if (i - 3 >= 0 && dp[i - 3] != -1) {
            if (dp[i - 3] + array[i] > dp[i]) {
                dp[i] = dp[i - 3] + array[i];
                prev[i] = i - 3;
            }
        }
    }

    if (dp[n - 1] == -1) {
        return make_pair(-1, vector<int>());
    }

    vector<int> temp;
    int cur = n - 1;
    while (cur != -1) {
        temp.push_back(cur + 1);
        cur = prev[cur];
    }
    vector<int> path;
    while (!temp.empty()) {
        path.push_back(temp.back());
        temp.pop_back();
    }


    return make_pair((int)dp[n - 1], path);
}

int main() {
    int size;
    cin >> size;
    vector<int> array(size);
    for (int i = 0; i < size; i++) {
        cin >> array[i];
    }
    auto answer = findOptimalPath(array);

    cout << answer.first << '\n';
    if (answer.first != -1) {
        for (int i = 0; i < answer.second.size(); i++) {
            cout << answer.second[i];
            if (i + 1 != answer.second.size())
                cout << ' ';
        }
        cout << endl;
    }

    return 0;
}