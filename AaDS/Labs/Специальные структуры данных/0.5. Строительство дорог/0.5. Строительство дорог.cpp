#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
class DisjointSetUnion {
	vector<int> parent;
	int connectivity_components_count;
public:
	DisjointSetUnion(const int& size) : connectivity_components_count(size) { parent.assign(size, -1); }
	int FindSet(const int& member) {
		if (parent[member] < 0) { return member; }
		parent[member] = FindSet(parent[member]);
		return parent[member];
	}

	void Union(const int& member1, const int& member2) {
		int rep1 = FindSet(member1);
		int rep2 = FindSet(member2);
		if (rep1 == rep2) return;
		if (parent[rep1] > parent[rep2]) {
			rep1 ^= rep2;
			rep2 ^= rep1;
			rep1 ^= rep2;
		}
		parent[rep1] += parent[rep2];
		parent[rep2] = rep1;
		connectivity_components_count--;
	}

	int getConnectivityComponentsCount() { return connectivity_components_count; }
};
void readFromFile(const string& filename, int& size, vector<pair<int, int>>& queries) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int queries_number;
	fin >> size >> queries_number;
	int first, second;
	for (int i = 0; i < queries_number; i++) {
		fin >> first >> second;
		queries.push_back({first, second});
	}
	fin.close();
}
void buildRoads(DisjointSetUnion& dsu, vector<pair<int, int>>& queries, vector<int>& components_count) {
	for (const auto& values : queries) {
		dsu.Union(values.first - 1, values.second - 1);
		components_count.push_back(dsu.getConnectivityComponentsCount());
	}
}
void writeToFile(const string& filename, vector<int>& components_count) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	for (int i = 0; i < components_count.size(); i++) {
		fout << components_count[i];
		if (i + 1 != components_count.size()) {
			fout << '\n';
		}
	}
	fout.close();
}
int main() {
	vector<pair<int, int>> queries;
	int size;
	readFromFile("input.txt", size, queries);
	DisjointSetUnion dsu(size);
	vector<int> components_count;
	buildRoads(dsu, queries, components_count);

	writeToFile("output.txt", components_count);
	return 0;
}