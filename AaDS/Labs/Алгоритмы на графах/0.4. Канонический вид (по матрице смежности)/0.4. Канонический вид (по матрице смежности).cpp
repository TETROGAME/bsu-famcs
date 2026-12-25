#include <fstream>
#include <vector>
using namespace std;

void readFromFile(const string& filename, int& vertex_count, vector<pair<int, int>>& edges) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	fin >> vertex_count;
	int temp;
	for (int i = 0; i < vertex_count; i++) {
		for (int j = 0; j < vertex_count; j++) {
			fin >> temp;
			if (temp) edges.push_back({ i + 1, j + 1 });
		}
	}
	fin.close();
}
void fillCanonicalRepresentation(vector<int>& canonical_representation, vector<pair<int, int>>& edges) {
	for (const auto& edge : edges) {
		if (!(edge.second - 1 > canonical_representation.size())) {
			canonical_representation[edge.second - 1] = edge.first;
		}
	}
}
void writeToFile(const string& filename, vector<int>& canonical_representation) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	for (int i = 0; i < canonical_representation.size(); i++) {
		fout << canonical_representation[i];
		if (i + 1 != canonical_representation.size()) fout << ' ';
	}
	fout.close();
}
int main() {
	vector<pair<int, int>> edges;
	int vertex_count;
	readFromFile("input.txt", vertex_count, edges);

	vector<int> canonical_representation(vertex_count);
	fillCanonicalRepresentation(canonical_representation, edges);

	writeToFile("output.txt", canonical_representation);
	return 0;
}