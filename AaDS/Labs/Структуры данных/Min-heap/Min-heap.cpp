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
	void extractMin() {

	}
	void insert(const T& element) {
		heap.push_back(element);
		int i = heap.size() - 1;
		while (i > 0){


		}
	}
	bool is_heap() {
		for (int i = 0; 2 * i + 1 < heap.size(); i++) {
			if (heap[2 * i + 1] < heap[i]) return false;
			if (2 * i + 2 < heap.size() && heap[2 * i + 2] < heap[i]) return false;
		}
		return true;
	}
};

int main() {
	return 0;
}