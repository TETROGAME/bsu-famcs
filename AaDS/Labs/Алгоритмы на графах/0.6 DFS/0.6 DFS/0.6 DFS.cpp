#include <iostream>
#include <fstream>
#include <stack>
#include <vector>
#include <algorithm>
using namespace std;
void readFromFile(const string& filename, vector<vector<int>>& adjacency_list) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int size;
	fin >> size;
	adjacency_list.resize(size);
	bool connected;
	for (int i = 0; i < size; i++) {
		for (int j = 0; j < size; j++) {
			fin >> connected;
			if (connected) {
				adjacency_list[i].push_back(j);
			}
		}
	}
	fin.close();
}

void dfs(const vector<vector<int>>& adjacency_list, vector<int>& labels, vector<bool>& visited) {
	int next = 0;
	stack<int> plates;
	for (int i = 0; i < adjacency_list.size(); i++) {
		if (!visited[i]) {
			plates.push(i);
			labels[i] = next;
			next++;
			visited[i] = true;
		}
		while (!plates.empty()) {
			bool found_unvisited_neighbour = false;
			int current = plates.top();
			for (const auto& vertex : adjacency_list[current]) {
				if (!visited[vertex]) {
					visited[vertex] = true;
					labels[vertex] = next;
					next++;
					plates.push(vertex);
					found_unvisited_neighbour = true;
					break;
				}
			}
			if(!found_unvisited_neighbour) plates.pop();
		}
	}
}
void writeToFile(const string& filename, const vector<int>& labels) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	for (int i = 0; i < labels.size(); i++) {
		fout << labels[i] + 1;
		if (i + 1 != labels.size()) fout << ' ';
	}
	fout.close();
}
int main() {
	vector<vector<int>> adjacency_list;
	readFromFile("input.txt", adjacency_list);

	vector<int> labels(adjacency_list.size(), 0);
	vector<bool> visited(adjacency_list.size(), false);
	dfs(adjacency_list, labels, visited);

	writeToFile("output.txt", labels);
	return 0;
}