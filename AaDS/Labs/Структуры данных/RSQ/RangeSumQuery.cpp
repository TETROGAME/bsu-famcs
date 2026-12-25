#include <iostream>
#include <vector>
using namespace std;
class RangeSumQuery {
	vector<long long> array;
	vector<long long> aux;
	int k;
public:
	RangeSumQuery(const vector<long long>& array) {
		int n = array.size();
		k = floor(sqrt(n));
		this->array = array;
		aux.assign(int(ceil(double(n) / k)), 0);
		for (int i = 0; i < n; i++) {
			aux[i / k] += this->array[i];
		}
	}
	long long findSum(const int& L, const int& R) {
		int auxL = floor(L / k);
		int auxR = floor((R - 1) / k);
		long long sum = 0;
		if (auxL == auxR) {
			for (int i = L; i < R; i++) { sum += array[i]; }
			return sum;
		}
		for (int i = L; i < (auxL + 1) * k; i++) { sum += array[i]; }
		for (int i = auxL + 1; i < auxR; i++) { sum += aux[i]; }
		for (int i = auxR * k; i < R; i++) { sum += array[i]; }
		return sum;
	}
	void add(const int& index, const long long& value) {
		array[index] += value;
		aux[floor(index / k)] += value;
	}
};

int main() {
	return 0;
}