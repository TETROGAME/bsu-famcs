#include <fstream>
#include <vector>
using namespace std;

void readFromFile(const string& filename, int& vertex_count, vector<pair<int, int>>& edges) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int edge_count;
	fin >> vertex_count >> edge_count;
	edges.resize(edge_count);
	int first, second;
	for (int i = 0; i < edge_count; i++) {
		fin >> first >> second;
		edges[i] = { first, second }; 
	}
	fin.close();
}
void fillMatrix(vector<vector<int>>& adjacency, vector<pair<int, int>>& edges) {
	for (const auto& edge : edges) { 
		adjacency[edge.first - 1][edge.second - 1] = 1;	
		adjacency[edge.second - 1][edge.first - 1] = 1;	
	}
}
void writeToFile(const string& filename, vector<vector<int>>& adjacency) {	
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	for (const auto& row : adjacency) {
		for (const auto& col : row) {
			fout << col << ' ';
		}
		fout << '\n';
	}
	fout.close();
}
int main() {
	vector<pair<int, int>> edges;
	int vertex_count;
	readFromFile("input.txt", vertex_count, edges);

	vector<vector<int>> adjacency(vertex_count, vector<int>(vertex_count, 0));
	fillMatrix(adjacency, edges);

	writeToFile("output.txt", adjacency);
	return 0;
}