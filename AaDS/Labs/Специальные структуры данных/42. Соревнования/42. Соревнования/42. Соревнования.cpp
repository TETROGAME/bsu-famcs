#include <iostream>
#include <algorithm>
#include <fstream>
#include <vector>
using namespace std;
class RangeMinQuery {
    vector<long long> array;
    vector<long long> aux;
    int n = 0;
    int blockSize = 1;
    int blockCount = 0;

    void rebuildBlock(int b) {
        int start = b * blockSize;
        int end = min(n, start + blockSize);
        long long max = LLONG_MAX;
        for (int i = start; i < end; ++i) max = min(max, array[i]);
        aux[b] = max;
    }

public:
    RangeMinQuery(const vector<long long>& arr) {
        n = static_cast<int>(arr.size());
        if (n == 0) {
            blockSize = 1;
            blockCount = 0;
            array.clear();
            aux.clear();
            return;
        }
        array = arr;
        blockSize = max(1, static_cast<int>(ceil(sqrt(static_cast<double>(n)))));
        blockCount = (n + blockSize - 1) / blockSize;
        aux.assign(blockCount, LLONG_MAX);
        for (int b = 0; b < blockCount; ++b) rebuildBlock(b);
    }

    long long findMin(int L, int R) const {
        if (L < 0 || R < 0 || L > R || R > n) exit(1);
        if (L == R) return LLONG_MAX;

        long long answer = LLONG_MAX;

        int startBlock = L / blockSize;
        int endBlock = (R - 1) / blockSize;

        if (startBlock == endBlock) {
            for (int i = L; i < R; ++i) answer = min(answer, array[i]);
            return answer;
        }

        int leftEnd = (startBlock + 1) * blockSize;
        int rightStart = endBlock * blockSize;
        for (int i = L; i < leftEnd; ++i) answer = min(answer, array[i]);
        for (int b = startBlock + 1; b < endBlock; ++b) answer = min(answer, aux[b]);
        for (int i = rightStart; i < R; ++i) answer = min(answer, array[i]);

        return answer;
    }

    void add(int index, long long value) {
        if (index < 0 || index >= n) return;
        array[index] = value;
        rebuildBlock(index / blockSize);
    }

    const long long& operator[](const int& index) const { return array[index]; }
    int size() const { return n; }

    void print() const {
        cout << "rmq:";
        for (const auto& el : array) {
            cout << ' ' << el;
        }
        cout << '\n';
    }
};
struct Result {
    long long first;
    long long second;
    long long third;
};
void readFromFile(const string& filename, vector<Result>& competitions) {
    ifstream fin(filename);
    if (!fin.is_open()) { exit(1); }
    int size;
    fin >> size;
    competitions.resize(size);
    long long first, second, third;
    for (int i = 0; i < size; i++) {
        fin >> first >> second >> third;
        competitions[i] = { first, second, third };
    }
    fin.close();
}

int findBestCount(const vector<Result>& competitions) {
    int counter = 0;
    int size = competitions.size();
    vector<long long> inf_arr(size, LLONG_MAX);
    RangeMinQuery third_competition_places_rmq(inf_arr); 
    for (int i = 0; i < size; i++) {
        long long second = competitions[i].second - 1;
        long long third = competitions[i].third - 1;
        long long min_third = third_competition_places_rmq.findMin(0, second);

        if (min_third > third + 1) counter++;
        third_competition_places_rmq.add(second, third + 1);
    }
    return counter;
}

void writeToFile(const string& filename, int answer) {
    ofstream fout(filename);
    if (!fout.is_open()) { exit(1); }
    fout << answer;
    fout.close();
}
int main() {
    vector<Result> competitions;
    readFromFile("input.txt", competitions);
    sort(competitions.begin(), competitions.end(), [&](Result a, Result b) { return a.first < b.first; });
    writeToFile("output.txt", findBestCount(competitions));
    return 0;
}