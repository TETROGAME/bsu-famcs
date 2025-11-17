#include <iostream>
#include <vector>
using namespace std;
const long long MOD = 1000000007;

long long power_by_mod(long long number, long long power) {
    long long result = 1;
    while (power > 0) {
        if (power % 2 == 1) {
            result = (result * number) % MOD;
        }
        number = (number * number) % MOD;
        power /= 2;
    }
    return result;
}
long long fact_mod(long long number) {
    long long result = 1;
    for (int i = 2; i <= number; i++) {
        result = (result * i) % MOD;
    }
    return result;
}

long long find_lines_number(int n, int k) {
    if (k == 0 || k == n) return 1;
    k = min(k, n - k);    
    return fact_mod(n) * power_by_mod(fact_mod(k), MOD - 2) % MOD * power_by_mod(fact_mod(n - k), MOD - 2) % MOD;
}
int main() {
    int n, k;
    cin >> n >> k;
    cout << find_lines_number(n, k);
    return 0;
}