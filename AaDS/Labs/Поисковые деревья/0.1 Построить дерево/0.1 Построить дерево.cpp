#include <iostream>
#include <fstream>
#include <vector>
using namespace std;
class BinarySearchTree {
private:
	class Node {
	public:
		int value;
		Node* left;
		Node* right;
		Node(const int& value = 0, Node* left = nullptr, Node* right = nullptr) {
			this->value = value;
			this->left = left;
			this->right = right;
		}
	};
	Node* root;

	void preOrderTraversalLeft(Node* current, vector<int>& vertexSequenceContainer) {
		if (current != nullptr) {
			vertexSequenceContainer.push_back(current->value);
			preOrderTraversalLeft(current->left, vertexSequenceContainer);
			preOrderTraversalLeft(current->right, vertexSequenceContainer);
		}
	}
public:
	BinarySearchTree() : root(nullptr) {}
	BinarySearchTree(const int& value) : root(new Node(value)) {}

	void addNode(const int& value) {
		auto current = this->root;
		Node* node = new Node(value);

		if (current == nullptr) {
			this->root = node;
			return;
		}

		while (true) {
			if (node->value == current->value) {
				delete node;
				return;
			}
			else if (node->value < current->value) {
				if (current->left == nullptr) {
					current->left = node;
					return;
				}
				current = current->left;
			}
			else if (node->value > current->value) {
				if (current->right == nullptr) {
					current->right = node;
					return;
				}
				current = current->right;
			}
		}
	}

	void getPreOrderTraversalLeft(vector<int>& vertexSequenceContaiter) {
		this->preOrderTraversalLeft(this->root, vertexSequenceContaiter);
	}

};

void fillTree(BinarySearchTree& tree, const vector<int>& treeKeys) {
	for (auto key : treeKeys) tree.addNode(key);
}


void readFromFile(const string& filename, vector<int>& treeKeys) {
	ifstream fin(filename);
	if (!fin.is_open()) cerr << "Error opening " << filename << " file";
	int temp;
	while (fin >> temp) treeKeys.push_back(temp);
	fin.close();
}
void writeToFile(const string& filename, vector<int>& result) {
	ofstream fout(filename);
	if (!fout.is_open()) cerr << "Error opening " << filename << " file";
	for (int i = 0; i < result.size(); i++) {
		fout << result[i];
		if (i + 1 != result.size())
			fout << '\n';
	}
	fout.close();
}

int main() {
	BinarySearchTree tree;
	vector<int> treeKeys;

	readFromFile("input.txt", treeKeys);
	fillTree(tree, treeKeys);

	vector<int> result;
	tree.getPreOrderTraversalLeft(result);
	writeToFile("output.txt", result);
	return 0;
}