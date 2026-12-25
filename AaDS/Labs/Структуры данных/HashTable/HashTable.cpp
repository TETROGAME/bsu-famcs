#include <iostream>
#include <vector>
using namespace std;
class HashTable {
	vector<int> array;
	int c;
	void doAdd(const int& value, const int& attempt) {
		if (attempt >= array.size()) return;
		int index = hash(value, attempt);
		if (array[index] == -1 || array[index] == value) {
			array[index] = value;
		}
		else {
			this->doAdd(value, attempt + 1);
		}
	}
public:
	HashTable(const int& size, const int& c) {
		array.resize(size, -1);
		this->c = c;
	}
	int hash(const int& value, const int& attempt) {
		return ((value % array.size()) + c * attempt) % array.size();
	}
	void add(const int& value) {
		doAdd(value, 0);
	}
};
int main() {
	return 0;
}