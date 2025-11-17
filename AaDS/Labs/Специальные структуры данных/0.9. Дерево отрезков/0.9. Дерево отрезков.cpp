#include <iostream>
#include <vector>
using namespace std;
class SegmentTree {
	vector<int> tree;
	void build(vector<int>& array, const int& v, const int& tl, const int& tr) {
		if (tl == tr - 1) {
			tree[v] = array[tl];
		}
		else {
			int tm = (tl + tr) / 2;
			build(array, v * 2 + 1, tl, tm);
			build(array, v * 2 + 2, tm, tr);
			tree[v] = tree[v * 2 + 1] + tree[v * 2 + 2];
		}
	}
public:
	SegmentTree(vector<int>& array) {
		tree.resize(4 * array.size());
		build(array, 0, 0, array.size());
	}
	
};
int main() {
	return 0;
}