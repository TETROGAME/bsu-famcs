#include <fstream>
#include <iostream>
#include <vector>
#include <queue>
using namespace std;
struct Edge {
	long long start;
	long long end;
	long long weight;
};
void readFromFile(const string& filename, vector<Edge>& edges, long long& vertex_count) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	long long edge_count;
	fin >> vertex_count >> edge_count;
	long long start, end, weight;
	for (long long i = 0; i < edge_count; i++) {
		fin >> start >> end >> weight;
		edges.push_back({ start, end, weight });
	}
	fin.close();
}
void fillAdjacencyList(vector<Edge>& edges, vector<vector<Edge>>& adjacency_list, const long long& vertex_count) {
	adjacency_list.resize(vertex_count);

	for (const auto& edge : edges) {
		adjacency_list[edge.start - 1].push_back({edge.start, edge.end, edge.weight});
		if(edge.start != edge.end){
			adjacency_list[edge.end - 1].push_back({ edge.end, edge.start, edge.weight });
		}
	}

}
long long deikstra(vector<vector<Edge>>& adjacency_list, const long long& vertex_count) {
	vector<bool> visited(vertex_count, false);

	vector<long long> distance(vertex_count, LLONG_MAX);
	distance[0] = 0;
	auto comparator = [](pair<long long, long long> a, pair<long long, long long> b) -> bool { return a > b; };
	priority_queue<pair<long long, long long>, vector<pair<long long, long long>>, decltype(comparator)> pq(comparator);
	long long starting_vertex = 0, starting_vertex_weight = 0;
	pq.push({ starting_vertex_weight, starting_vertex });

	while (!pq.empty()) {
		auto temp = pq.top();
		long long vertex_weight = temp.first, vertex = temp.second;
		pq.pop();

		if (!visited[vertex]) {
			visited[vertex] = true;
			if (vertex_weight <= distance[vertex]) {
				for (const auto& edge : adjacency_list[vertex]) {
					long long edge_end = edge.end - 1;
					long long weight = edge.weight;
					if (distance[edge_end] > distance[vertex] + weight) {
						distance[edge_end] = distance[vertex] + weight;
						pq.push({ distance[edge_end], edge_end });
					}
				}
			}
		}
	}
	for (const auto& el : distance) cout << el << ' ';
	return distance[vertex_count - 1];
}
void writeToFile(const string& filename, const long long& answer) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	fout << answer;
	fout.close();
}
int main() {
	vector<Edge> edges; long long vertex_count = 0;
	readFromFile("input.txt", edges, vertex_count);

	vector<vector<Edge>> adjacency_list;
	fillAdjacencyList(edges, adjacency_list, vertex_count);

	writeToFile("output.txt", deikstra(adjacency_list, vertex_count));
	return 0;
}