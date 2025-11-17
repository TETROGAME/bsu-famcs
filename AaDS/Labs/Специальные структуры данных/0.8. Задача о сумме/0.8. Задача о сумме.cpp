#include <iostream>
#include <string>
#include <vector>
#include <cmath>
using namespace std;
struct Query {
	string type;
	int argument1;
	int argument2;
	Query(const string& type = "", const int& argument1 = 0, const int& argument2 = 0) :
		type(type), argument1(argument1), argument2(argument2) {}
};
class RangeSumQuery {
	vector<long long> array;
	vector<long long> aux;
	int k;
public:
	RangeSumQuery(const vector<long long>& array) {
		int n = array.size();
		k = floor(sqrt(n));
		this->array = array;
		aux.assign(int(ceil(double(n)/k)), 0);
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
void readInformation(vector<long long>& array, vector<Query>& queries) {
	int size;
	cin >> size;
	array.resize(size);
	for (int i = 0; i < size; i++) {
		cin >> array[i];
	}
	string type;
	int arg1, arg2, queries_number;
	cin >> queries_number;
	queries.resize(queries_number);
	for (int i = 0; i < queries_number; i++) {
		cin >> type >> arg1 >> arg2;
		queries[i] = { type, arg1, arg2 };
	}	
}
void answerQueries(RangeSumQuery& rsq, vector<Query>& queries, vector<long long>& resulting_sums) {
	for (const Query& query : queries) {
		if (query.type == "FindSum") {
			resulting_sums.push_back(rsq.findSum(query.argument1, query.argument2));
		}
		else if (query.type == "Add") {
			rsq.add(query.argument1, query.argument2);
		}
	}
}
void writeInformation(const vector<long long>& resulting_sums) {
	for (const long long& sum : resulting_sums) cout << sum << '\n';
}
int main() {
	ios_base::sync_with_stdio(0);
	cin.tie(0);
	vector<long long> array;
	vector<Query> queries;
	readInformation(array, queries);

	RangeSumQuery rsq(array);
	vector<long long> resulting_sums;
	answerQueries(rsq, queries, resulting_sums);
	writeInformation(resulting_sums);
	return 0;
}