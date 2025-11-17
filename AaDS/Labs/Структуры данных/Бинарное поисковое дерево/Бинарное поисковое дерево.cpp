#include <vector>
#include <iostream>
#include <random>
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
    bool isInTree(const int& value) {
        auto current = this->root;
        while (current != nullptr) {
            if (value == current->value) return true;
            else if (value < current->value) current = current->left;
            else if (value > current->value) current = current->right;
        }
        return false;
    }
    Node* findMin(Node* current) {
        if (current == nullptr) return nullptr;
        if (current->left == nullptr) return current;
        return findMin(current->left);
    }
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
    void getPreOrderTraversalRight(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            vertexSequenceContainer.push_back(current->value);
            getPreOrderTraversalRight(current->right, vertexSequenceContainer);
            getPreOrderTraversalRight(current->left, vertexSequenceContainer);
        }
    }
    void getInOrderTraversalLeft(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            getInOrderTraversalLeft(current->left, vertexSequenceContainer);
            vertexSequenceContainer.push_back(current->value);
            getInOrderTraversalLeft(current->right, vertexSequenceContainer);
        }
    }
    void getInOrderTraversalRight(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            getInOrderTraversalRight(current->right, vertexSequenceContainer);
            vertexSequenceContainer.push_back(current->value);
            getInOrderTraversalRight(current->left, vertexSequenceContainer);
        }
    }
    void getPostOrderTraversalLeft(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            getPostOrderTraversalLeft(current->left, vertexSequenceContainer);
            getPostOrderTraversalLeft(current->right, vertexSequenceContainer);
            vertexSequenceContainer.push_back(current->value);
        }
    }
    void getPostOrderTraversalRight(Node* current, vector<int>& vertexSequenceContainer) const {
        if (current != nullptr) {
            getPostOrderTraversalRight(current->right, vertexSequenceContainer);
            getPostOrderTraversalRight(current->left, vertexSequenceContainer);
            vertexSequenceContainer.push_back(current->value);
        }
    }
};

void fillTree(BinarySearchTree& tree, const vector<int>& treeKeys) {
    for (auto elem : treeKeys) tree.addNode(elem);
}

int main() {
    BinarySearchTree tree;
    const int treeKeysNumber = 45;
    vector<int> treeKeys(treeKeysNumber);
    for (int i = 0; i < treeKeysNumber; ++i) treeKeys[i] = i + 1;

    std::random_device rd;
    std::mt19937 g(rd());
    std::shuffle(treeKeys.begin(), treeKeys.end(), g);
    fillTree(tree, treeKeys);

    vector<int> container;

    tree.getPreOrderTraversalLeft(tree.getRoot(), container);
    cout << "PreOrderTraversalLeft:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    tree.getPreOrderTraversalRight(tree.getRoot(), container);
    cout << "PreOrderTraversalRight:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    tree.getInOrderTraversalLeft(tree.getRoot(), container);
    cout << "InOrderTraversalLeft:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    tree.getInOrderTraversalRight(tree.getRoot(), container);
    cout << "InOrderTraversalRight:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    tree.getPostOrderTraversalLeft(tree.getRoot(), container);
    cout << "PostOrderTraversalLeft:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    tree.getPostOrderTraversalRight(tree.getRoot(), container);
    cout << "PostOrderTraversalRight:\n";
    for (auto el : container) cout << el << ' ';
    cout << "\n\n";
    container.clear();

    return 0;
}