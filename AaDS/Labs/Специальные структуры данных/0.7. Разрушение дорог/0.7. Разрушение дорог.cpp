#include <iostream>
#include <string>
#include <fstream>
#include <algorithm>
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
	void print() {
		for (const auto& el : parent) { cout << el << ' '; }
		cout << '\n';
	}

	int getConnectivityComponentsCount() { return connectivity_components_count; }
};
void readFromFile(const string& filename, int& cities_count, int& roads_count, vector<pair<int, int>>& roads, vector<int>& earfquake) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int q;
	fin >> cities_count >> roads_count >> q;
	roads.resize(roads_count);
	earfquake.resize(q);

	int temp1, temp2;
	for (int i = 0; i < roads_count; i++) {
		fin >> temp1 >> temp2;
		roads[i] = { temp1, temp2 };
	}
	for (int i = 0; i < q; i++) {
		fin >> earfquake[i];
	}
	fin.close();
}
void solve(DisjointSetUnion& dsu, const int& roads_count, vector<pair<int, int>>& roads, vector<int>& earfquake, string& answer) {
	vector<bool> tornDown(roads_count, 0);
	for (const auto& el : earfquake) tornDown[el - 1] = true;
	for (int i = 0; i < roads_count; i++) if (!tornDown[i]) dsu.Union(roads[i].first - 1, roads[i].second - 1);
	for (int i = earfquake.size() - 1; i >= 0; i--) {
		if (dsu.getConnectivityComponentsCount() != 1) answer += '0';
		else answer += '1';

		auto road_to_build = roads[earfquake[i] - 1];
		dsu.Union(road_to_build.first - 1, road_to_build.second - 1);
	}
	reverse(answer.begin(), answer.end());
}
void writeToFile(const string& filename, const string& answer) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	fout << answer;
	fout.close();
}
int main() {
	vector<pair<int, int>> roads;
	vector<int> earfquake;
	int cities_count, roads_count;
	readFromFile("input.txt", cities_count, roads_count, roads, earfquake);
	DisjointSetUnion dsu(cities_count);
	string answer = "";
	solve(dsu, roads_count, roads, earfquake, answer);
	writeToFile("output.txt", answer);
	return 0;
}