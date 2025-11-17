#include <fstream>
#include <iostream>
#include <vector>
#include <string>
using namespace std;

void readFromFile(const string& filename, int& vertex_count, vector<pair<int, int>>& edges) {
    ifstream fin(filename);
    if (!fin.is_open()) {
        cerr << "Cannot open input file\n";
        exit(1);
    }
    int edge_count;
    fin >> vertex_count >> edge_count;
    edges.resize(edge_count);
    for (int i = 0; i < edge_count; ++i) {
        int u, v;
        fin >> u >> v;
        edges[i] = { u, v };
    }
    fin.close();
}
void fillAdjacency(vector<vector<int>>& adjacency, const vector<pair<int, int>>& edges) {
    for (auto& e : edges) {
        int u = e.first;
        int v = e.second;
        adjacency[u].push_back(v);
        adjacency[v].push_back(u);
    }
}
void writeToFile(const string& filename, const vector<vector<int>>& adjacency) {
    ofstream fout(filename);
    if (!fout.is_open()) { exit(1); }
    for (int i = 1; i < (int)adjacency.size(); ++i) {
        fout << adjacency[i].size();
        for (int v : adjacency[i]) {
            fout << ' ' << v;
        }
        fout << '\n';
    }
    fout.close();
}

int main() {
    vector<pair<int, int>> edges;
    int vertex_count = 0;
    readFromFile("input.txt", vertex_count, edges);

    vector<vector<int>> adjacency(vertex_count + 1);
    fillAdjacency(adjacency, edges);

    for (const auto& row : adjacency) {
        for (const auto& col : row) {
            cout << ' ' << col;
        }
        cout << '\n';
    }
    writeToFile("output.txt", adjacency);
    return 0;
}