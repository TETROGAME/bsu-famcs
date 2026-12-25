#include <iostream>
#include <vector>
using std::vector;
using std::cout;
// Система хранения в одном массиве:
// i-й элемент массива представляет элемент множества со значением i
// array[i] хранит:
//		a) В случае обычного элемента множества - значение i представителя множества
//		b) В случае представителя множества - отрицательное число, по модулю равное числу элементов в множестве этого представителя
class DisjointSetUnion {
	vector<int> parent;
public:
	DisjointSetUnion(const int& size) { parent.assign(size, -1);	}
    int FindSet(const int& member) {
        if (parent[member] < 0) { return member; }
        parent[member] = FindSet(parent[member]);
        return parent[member];
    }

    void Union(const int& member1, const int& member2) {
        int rep1 = FindSet(member1);
        int rep2 = FindSet(member2);
        if (rep1 == rep2) return;
        if (parent[rep1] > parent[rep2]) {
            rep1 ^= rep2;
            rep2 ^= rep1;
            rep1 ^= rep2;
        }
        parent[rep1] += parent[rep2];
        parent[rep2] = rep1;
    }

	void print() {
		for (const auto& el : parent) {
			cout << el << ' ';
		} cout << '\n';
	}

};

int main() {
	DisjointSetUnion dsushka(5);
	dsushka.print();
	dsushka.Union(0, 2);
	dsushka.print();
	return 0;
}