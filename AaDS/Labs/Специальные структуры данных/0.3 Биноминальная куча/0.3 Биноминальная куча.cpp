#include <fstream>
#include <iostream>
#include <cmath>
#include <vector>
#include <algorithm>
#include <bitset>
namespace solution {
	using std::cout;
	using std::string;
	using std::ofstream;
	using std::ifstream;
	using std::vector;
	using std::bitset;
	using std::reverse;
}
using namespace solution;
void readFromFile(const string& filename, long long& n) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	fin >> n;
	fin.close();
}
void solve(long long& n, vector<long long>& vertexSequence) {
	for (int i = 0; i < 64; i++) {
		if ((n & (1LL << i)) != 0) {
			vertexSequence.push_back(i);
		}
	}
}
void writeToFile(const string& filename, vector<long long>& vertexSequence, const long long& n) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	for (long long i = 0; i < vertexSequence.size(); i++) {
		fout << vertexSequence[i];
		if (i + 1 < vertexSequence.size()) fout << '\n';
	}
}
int main() {
	long long n = 0;
	readFromFile("input.txt", n);
	vector<long long> vertexSequence;
	solve(n, vertexSequence);
	for (const auto& el : vertexSequence) cout << el << ' ';
	writeToFile("output.txt", vertexSequence, n);
	return 0;
}