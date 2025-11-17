#include <vector>
#include <iostream>
#include <fstream>
using namespace std;

class Node {
public:
    int value;
    Node* left;
    Node* right;
    int mark;
    int semipathLength;
    int depth;
    Node(const int& value = 0, Node* left = nullptr, Node* right = nullptr,
        const int& mark = 0, const int& semipathLength = 0, const int& depth = 0) {
        this->value = value;
        this->left = left;
        this->right = right;
        this->mark = mark;
        this->semipathLength = semipathLength;
        this->depth;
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

    void getPreOrderTraversalLeft(Node* current, vector<Node*>& vertexSequenceContainer) const {
        if (current != nullptr) {
            vertexSequenceContainer.push_back(current);
            getPreOrderTraversalLeft(current->left, vertexSequenceContainer);
            getPreOrderTraversalLeft(current->right, vertexSequenceContainer);
        }
    }
    void markTree(Node* current) const {
        if (current != nullptr) {
            markTree(current->left);
            markTree(current->right);
            if (!current->left || !current->right) {
                if (current->left == nullptr && current->right == nullptr) { current->mark = 0; }
                else if (current->left) {
                    current->mark = current->left->mark + 1;
                }
                else {
                    current->mark = current->right->mark + 1;
                }
            }
            else {
                current->mark = std::max(current->left->mark, current->right->mark) + 1;
            }
        }
    }
    void markDepth(Node* current, int depth) {
        if (!current) return;
        current->depth = depth;
        markDepth(current->left, depth + 1);
        markDepth(current->right, depth + 1);
    }
    Node* findMaxSemipathRoot(Node* current) {
        int max_length = -1;
        Node* semipathRoot = nullptr;
        if (current != nullptr) {
            findMaxSemipathRoot(current->left);
            findMaxSemipathRoot(current->right);
            if (current->left == nullptr && current->right == nullptr) {
                max_length = 0;
                semipathRoot = current;
            }
            else if (current->left == nullptr || current->right == nullptr) {
                max_length = current->left ? (current->left->mark + 1) : (current->right->mark + 1);
                semipathRoot = current;
            }
            else if (current->left != nullptr && current->right != nullptr) {
                max_length = current->left->mark + current->right->mark + 2;
                semipathRoot = current;
            }
            current->semipathLength = max_length;
        }
        return semipathRoot;
    }
};

void readFromFile(const string& filename, BinarySearchTree& tree) {
    ifstream fin(filename);
    if (!fin.is_open()) exit(1);
    int temp;
    while (fin >> temp) tree.addNode(temp);
    fin.close();
}
void solve(BinarySearchTree& tree) {
    tree.markTree(tree.getRoot());
    tree.markDepth(tree.getRoot(), 0);
    vector<Node*> nodes;
    tree.getPreOrderTraversalLeft(tree.getRoot(), nodes);
    int maxSemipathLength = -1;
    for (Node* node : nodes) {
        tree.findMaxSemipathRoot(node);
        if (node->semipathLength > maxSemipathLength) {
            maxSemipathLength = node->semipathLength;
        }
    }

    vector<Node*> maxSemipaths;
    for (Node* node : nodes) {
        if (node->semipathLength == maxSemipathLength) {
            maxSemipaths.push_back(node);
        }
    }
    Node* toDelete = nullptr;
    int bestDepth = INT_MAX;
    for (Node* node : nodes) {
        if (node->semipathLength == maxSemipathLength) {
            if (node->depth < bestDepth) {
                bestDepth = node->depth;
                toDelete = node;
            }
            // Optional tie-breaker (uncomment if you want deterministic behavior on same depth):
            // else if (node->depth == bestDepth && node->value < toDelete->value) {
            //     toDelete = node;
            // }
        }
    }

    if (toDelete) {
        tree.deleteNode(toDelete->value);
    }
}
void writeToFile(const string& filename, BinarySearchTree& tree) {
    vector<Node*> result;
    tree.getPreOrderTraversalLeft(tree.getRoot(), result);
    ofstream fout(filename);
    if (!fout.is_open()) exit(1);
    for (int i = 0; i < result.size(); i++) {
        fout << result[i]->value;
        if (i + 1 != result.size()) {
            fout << '\n';
        }
    }
    fout.close();
}
int main() {
    BinarySearchTree tree;
    readFromFile("in.txt", tree);
    solve(tree);
    writeToFile("out.txt", tree);
    return 0;
}