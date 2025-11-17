#include <fstream>
#include <iostream>
#include <queue>
using namespace std;
void readFromFile(const string& filename, deque<long long>& occurencies) {
	ifstream fin(filename);
	if (!fin.is_open()) { exit(1); }
	long long size;
	fin >> size;
	long long temp;
	for (long long i = 0; i < size; i++) {
		fin >> temp;
		occurencies.push_back(temp);
	}
	fin.close();
}
long long findMin(deque<long long>& occurencies, deque<long long>& auxiliary) {
	long long val;
	if (auxiliary.empty()) {
		val = occurencies.front();
		occurencies.pop_front();
	}
	else if (occurencies.empty()) {
		val = auxiliary.front();
		auxiliary.pop_front();
	}
	else {
		if (occurencies.front() < auxiliary.front()) {
			val = occurencies.front();
			occurencies.pop_front();
		}
		else {
			val = auxiliary.front();
			auxiliary.pop_front();
		}
	}
	return val;
}
long long huffmanCoding(deque<long long>& occurencies) {
	long long sum = 0;
	deque<long long> auxiliary; 
	long long first, second;
	while (occurencies.size() + auxiliary.size() > 1) {
		first = findMin(occurencies, auxiliary);
		second = findMin(occurencies, auxiliary);
		sum += (first + second);
		auxiliary.push_back(first + second);
	}
	return sum;
}
void writeToFile(const string& filename, const long long& answer) {
	ofstream fout(filename);
	if (!fout.is_open()) { exit(1); }
	fout << answer;
	fout.close();
}
int main() {
	deque<long long> occurencies;
	readFromFile("huffman.in", occurencies);
	writeToFile("huffman.out", huffmanCoding(occurencies));
	return 0;
}