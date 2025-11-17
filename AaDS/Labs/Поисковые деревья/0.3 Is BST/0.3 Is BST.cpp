#include <vector>
#include <iostream>
#include <fstream>
#include <climits>
using namespace std;

struct Node {
    int value;
    int whatLineCameFrom;
    char direction;
    pair<long long, long long> interval;
    Node(int value = 0, int whatLineCameFrom = 0, char direction = ' ', pair<long long, long long> interval = make_pair(LLONG_MIN, LLONG_MAX))
        : value(value), whatLineCameFrom(whatLineCameFrom), direction(direction), interval(interval) {
    }
};

void readFromFile(const string& filename, vector<Node>& tree) {
    ifstream fin(filename);
    if (!fin.is_open()) { exit(1); }
    int lines_number;
    int root;
    fin >> lines_number;
    fin >> root;
    tree.push_back(Node(root));
    if (lines_number > 1) {
        for (int i = 0; i < lines_number; i++) {
            int value, line;
            char direction;
            fin >> value >> line >> direction;
            tree.push_back(Node(value, line, direction));
        }
    }
    fin.close();
}

void fillIntervals(vector<Node>& tree) {
    for (int i = 1; i < tree.size(); i++) {
        long long left = tree[0].interval.first;
        long long right = tree[0].interval.second;
        if (tree[i].direction == 'L') {
            left = tree[tree[i].whatLineCameFrom - 1].interval.first;
            right = (long long)tree[tree[i].whatLineCameFrom - 1].value - 1;
        }
        else if (tree[i].direction == 'R') {
            left = (long long)tree[tree[i].whatLineCameFrom - 1].value;
            right = tree[tree[i].whatLineCameFrom - 1].interval.second;
        }
        tree[i].interval = make_pair(left, right);

         cout << "Interval for " << tree[i].value << '\n';
         cout << '[' << tree[i].interval.first << ", " << tree[i].interval.second << ']' << '\n';
    }
}

bool isBST(vector<Node>& tree) {
    for (const Node& node : tree) {
        bool condition =
            (node.interval.first > node.interval.second) ||
            ((long long)node.value < node.interval.first) ||
            ((long long)node.value > node.interval.second);
        if (condition) return false;
    }
    return true;
}

void writeToFile(const string& filename, const bool& result) {
    ofstream fout(filename);
    if (!fout.is_open()) { exit(1); }
    fout << (result ? "YES" : "NO");
    fout.close();
}

int main() {
    vector<Node> tree;
    readFromFile("bst.in", tree);

    if (tree.size() == 1) {
        writeToFile("bst.out", true);
        return 0;
    }

    fillIntervals(tree);
    bool answer = isBST(tree);
    writeToFile("bst.out", answer);
    return 0;
}