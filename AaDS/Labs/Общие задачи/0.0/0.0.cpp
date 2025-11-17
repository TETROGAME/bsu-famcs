#include <fstream>
#include <iostream>
#include <vector>
#include <set>
int main() {
	std::fstream fin("input.txt");
	long long num;
	std::set<long long> unique;
	if (fin.is_open()) {
		while (fin >> num) {
			unique.insert(num);
		}
	}
	else {
		std::cout << "Error opening input.txt file";
	}
	fin.close();
	
	long long sum = 0;
	for (auto it = unique.begin(); it != unique.end(); it++) {
		sum += *it;
	}
	std::ofstream fout("output.txt");
	if (fout.is_open()) {
		fout << sum;
	}
	else {
		std::cout << "Error opening output.txt file";
	}
	fout.close();
	return 0;
}