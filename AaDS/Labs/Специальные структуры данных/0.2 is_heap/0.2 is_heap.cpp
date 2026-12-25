#include <iostream>
#include <fstream>
#include <vector>
namespace solution {
	using std::vector;
	using std::string;
	using std::ifstream;
	using std::ofstream;
}
using namespace solution;
template <typename T>
class MinHeap {
private:
	vector<T> heap;
public:
	MinHeap() : heap(vector<T>()) {}
	MinHeap(vector<T>& values) : heap(values) {}
	T& getMin() { return heap[0]; }
	bool is_heap() {
		for (int i = 0; 2 * i + 1 < heap.size(); i++) {
			if (heap[2 * i + 1] < heap[i]) return false;
			if (2 * i + 2 < heap.size() && heap[2 * i + 2] < heap[i]) return false;
		}
		return true;
	}
};


void readFromFile(const string& filename, vector<int>& elements) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int size;
	fin >> size;
	elements.resize(size);
	for (int i = 0; i < size; i++) {
		fin >> elements[i];
	}
	fin.close();
}

void writeToFile(const string& filename, MinHeap<int>& heap) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	heap.is_heap() ? fout << "Yes" : fout << "No";
	fout.close();
}
int main() {
	vector<int> elements;
	readFromFile("input.txt", elements);
	MinHeap<int> heap(elements);
	writeToFile("output.txt", heap);
	return 0;
}