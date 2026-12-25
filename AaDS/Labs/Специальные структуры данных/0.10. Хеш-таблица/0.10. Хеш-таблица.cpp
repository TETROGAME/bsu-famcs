#include <fstream>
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
	HashTable() {
		array.resize(1);
		c = 0;
	}
	HashTable(const int& size, const int& c) {
		array.resize(size, -1);
		this->c = c;
	}
	void resize(const int& new_size, const int& new_c) {
		array.clear();
		array.resize(new_size, -1);
		c = new_c;
	}
	const vector<int>& getArray() const { return array; }

	int hash(const int& value, const int& attempt) {
		return ((value % array.size()) + c * attempt) % array.size();
	}
	void add(const int& value) {
		doAdd(value, 0);
	}
};

void readFromFile(const string& filename, HashTable& ht) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	int size, c, numbers_count;
	fin >> size >> c >> numbers_count;
	ht.resize(size, c);
	int temp;
	for (int i = 0; i < numbers_count; i++) {
		fin >> temp;
		ht.add(temp);
	}
	fin.close();
}

void writeToFile(const string& filename, const HashTable& ht) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	auto array = ht.getArray();
	for (int i = 0; i < array.size(); i++) {
		fout << array[i];
		if (i + 1 != array.size()) fout << ' ';
	}
	fout.close();
}
int main() {
	HashTable ht;
	readFromFile("input.txt", ht);
	writeToFile("output.txt", ht);
	return 0;
}