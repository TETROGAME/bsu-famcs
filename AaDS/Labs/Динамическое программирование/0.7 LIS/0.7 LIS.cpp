#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
int lower_bound(vector<int>& array, int& target) {
	int l = 0;
	int r = array.size();
	int mid;
	while (l < r) {
		mid = l + (r - l) / 2;
		if (array[mid] < target) {
			l = mid + 1;
		}
		else {
			r = mid;
		}
	}
	return l;
}
int lis(vector<int>& array) {
	if (array.empty()) {
		return 0;
	}
	vector<int> tail;
	tail.reserve(array.size());
	tail.push_back(array[0]);
	for (int i = 1; i < array.size(); i++) {
		if (array[i] > tail[tail.size()-1]) {
			tail.push_back(array[i]);
		}
		else{
			tail[lower_bound(tail, array[i])] = array[i];
		}
	}

	return tail.size();
} 
int main() {
	const string input_filename = "input.txt";
	const string output_filename = "output.txt";
	ifstream fin(input_filename);
	if (!fin.is_open()) {
		std::cerr << "Error opening \"" << input_filename << "\" file";
		return 1;
	}
	int n;
	fin >> n;
	vector<int> array;
	array.reserve(n);
	int value;
	while (fin >> value) {
		array.push_back(value);
	}
	ofstream fout(output_filename);
	if (!fout.is_open()) {
		std::cerr << "Error opening \"" << output_filename << "\" file";
		return 1;
	}

	fout << lis(array);
	return 0;
}