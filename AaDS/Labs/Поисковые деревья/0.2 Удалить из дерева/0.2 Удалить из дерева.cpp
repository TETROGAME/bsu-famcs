#include <vector>
#include <iostream>
#include <fstream>
using namespace std;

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
class BinarySearchTree {
private:
    Node* root;

    static void deleteTree(Node* node) {
        if (node) {
            deleteTree(node->left);
            deleteTree(node->right);
            delete node;
        }
    }
public:
    BinarySearchTree() : root(nullptr) {}
    BinarySearchTree(const int& value) : root(new Node(value)) {}

    ~BinarySearchTree() {
        deleteTree(root);
    }

    Node* getRoot() { return this->root; }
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
    void deleteNode(const int& value) {
        Node* current = this->root;
        Node* parent = nullptr;
        while (current != nullptr) {
            if (value == current->value) {
                if (current->left == nullptr && current->right == nullptr) {
                    if (parent == nullptr) {
                        this->root = nullptr;
                        delete current;
                    }
                    else if (current == parent->left) {
                        parent->left = nullptr;
                        delete current;
                    }
                    else if (current == parent->right) {
                        parent->right = nullptr;
                        delete current;
                    }
                }
                else if ((current->left == nullptr || current->right == nullptr)) {
                    Node* child = current->left ? current->left : current->right;
                    if (parent == nullptr) {
                        this->root = child;
                        delete current;
                    }
                    else if (current == parent->left) {
                        parent->left = child;
                        delete current;
                    }
                    else if (current == parent->right) {
                        parent->right = child;
                        delete current;
                    }
                }
                else if (current->left != nullptr && current->right != nullptr) {
                    Node* successorParent = current;
                    Node* successor = current->right;
                    while (successor->left != nullptr) {
                        successorParent = successor;
                        successor = successor->left;
                    }
                    current->value = successor->value;
                    if (successorParent->left == successor) {
                        successorParent->left = successor->right;
                    }
                    else {
                        successorParent->right = successor->right;
                    }
                    delete successor;
                }
                return;
            }
            else if (value < current->value) {
                parent = current;
                current = current->left;
            }
            else if (value > current->value) {
                parent = current;
                current = current->right;
            }
        }
    }

    void getPreOrderTraversalLeft(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            vertexSequenceContainer.push_back(current->value);
            getPreOrderTraversalLeft(current->left, vertexSequenceContainer);
            getPreOrderTraversalLeft(current->right, vertexSequenceContainer);
        }
    }
};

void fillTree(BinarySearchTree& tree, const vector<int>& treeKeys) {
    for (auto elem : treeKeys) tree.addNode(elem);
}
void readFromFile(const string& filename, vector<int>& container, int& targetKey) {
    ifstream fin(filename);
    if (!fin.is_open()) { exit(1); }
    fin >> targetKey;
    int temp;
    while (fin >> temp) { container.push_back(temp); }
    fin.close();
}
void writeToFile(const string& filename, vector<int>& result) {
    ofstream fout(filename);
    if (!fout.is_open()) { exit(1); }
    for (int i = 0; i < result.size(); i++) {
        fout << result[i];
        if (i + 1 != result.size()) {
            fout << '\n';
        }
    }
    fout.close();
}
int main() {
    BinarySearchTree tree;
    vector<int> treeKeys;
    int targetKey;

    readFromFile("input.txt", treeKeys, targetKey);
    fillTree(tree, treeKeys);

    tree.deleteNode(targetKey);
    vector<int> result;
    tree.getPreOrderTraversalLeft(tree.getRoot(), result);
    writeToFile("output.txt", result);
    return 0;
}