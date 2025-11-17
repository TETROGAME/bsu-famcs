#include <iostream>
#include <vector>
using namespace std;
int lower_bound(const vector<int>& array, int target) {
    int left = 0;
    int right = array.size();
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (array[mid] < target)
            left = mid + 1;
        else
            right = mid;
    }
    return left;
}
int upper_bound(const vector<int>& array, int target) {
    int left = 0;
    int right = array.size();
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (array[mid] <= target)
            left = mid + 1;
        else
            right = mid;
    }
    return left;
}
int main()
{
    int array_size;
    cin >> array_size;
    int temp;
    vector<int> array;
    for (int i = 0; i < array_size; i++) {
        cin >> temp;
        array.push_back(temp);
    }
    int target_size;
    cin >> target_size;
    vector<int> target_array;
    for (int i = 0; i < target_size; i++) {
        cin >> temp;
        target_array.push_back(temp);
    }

    int b; // 1, если число найдено, иначе 0
    int l; // индекс первого элемента => целевого
    int r; // индекс первого элемента > целевого
    for (int i = 0; i < target_size; i++) {
        l = lower_bound(array, target_array[i]);
        r = upper_bound(array, target_array[i]);
        b = (l < array_size && array[l] == target_array[i]) ? 1 : 0;
        cout << b << ' ' << l << ' ' << r << '\n';
    }
    return 0;
}
