#include <fstream>
#include <vector>
using namespace std;

void readFromFile(const string &filename, vector<pair<int, int>> &edges) {
  ifstream fin(filename);
  if (!fin.is_open()) {
    exit(1);
  }
  int edge_count;
  fin >> edge_count;
  edges.resize(edge_count);
  int first, second;
  for (int i = 0; i < edge_count; i++) {
    fin >> first >> second;
    edges[i] = {first, second};
  }
  fin.close();
}
void fillCanonicalRepresentation(vector<int> &canonical_representation,
                                 vector<pair<int, int>> &edges) {
  for (const auto &edge : edges) {
    if (!(edge.second - 1 > canonical_representation.size())) {
      canonical_representation[edge.second - 1] = edge.first;
    }
  }
}
void writeToFile(const string &filename,
                 vector<int> &canonical_representation) {
  ofstream fout(filename);
  if (!fout.is_open()) {
    exit(1);
  }
  for (int i = 0; i < canonical_representation.size(); i++) {
    fout << canonical_representation[i];
    if (i + 1 != canonical_representation.size())
      fout << ' ';
  }
  fout.close();
}
int main() {
  vector<pair<int, int>> edges;
  readFromFile("input.txt", edges);

  vector<int> canonical_representation(edges.size());
  fillCanonicalRepresentation(canonical_representation, edges);

  writeToFile("output.txt", canonical_representation);
  return 0;
}
