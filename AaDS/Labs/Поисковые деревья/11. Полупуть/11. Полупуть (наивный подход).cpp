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
    Node(const int& value = 0, Node* left = nullptr, Node* right = nullptr,
        const int& mark = 0, const int& semipathLength = 0) {
        this->value = value;
        this->left = left;
        this->right = right;
        this->mark = mark;
        this->semipathLength = semipathLength;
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
    pair<int, Node*> getDeepest(Node* current) {
        if (current == nullptr) return { -1, nullptr };
        if (current->left == nullptr && current->right == nullptr) return { 0, current };
        auto left = getDeepest(current->left);
        auto right = getDeepest(current->right);
        if (left.first > right.first)      return { left.first + 1, left.second };
        else if (right.first > left.first) return { right.first + 1, right.second };
        else {
            if (left.second && right.second) {
                return { left.first + 1, (left.second->value < right.second->value) ? left.second : right.second };
            }
            return { left.first + 1, left.second ? left.second : right.second };
        }
    }
    pair<Node*, Node*> findMinEnds(Node* current) {
        if (current == nullptr) return { nullptr, nullptr };
        auto leftDeep = getDeepest(current->left);
        auto rightDeep = getDeepest(current->right);
        Node* leftEnd = leftDeep.second;
        Node* rightEnd = rightDeep.second;
        if (current->left == nullptr && current->right == nullptr) return { current, current };
        if (current->left != nullptr && current->right == nullptr) return { leftEnd, current };
        if (current->left == nullptr && current->right != nullptr) return { current, rightEnd };
        return { leftEnd, rightEnd };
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
    int min_sum = INT_MAX;
    Node* toDelete = nullptr;
    for (Node* node : maxSemipaths) {
        auto ends = tree.findMinEnds(node);
        int current_sum = 0;
        if (ends.first != nullptr) current_sum += ends.first->value;
        if (ends.second != nullptr) current_sum += ends.second->value;

        std::cout << "Node " << node->value << ": semipathLength=" << node->semipathLength
            << ", endpoints=(" << (ends.first ? ends.first->value : -1) << "," << (ends.second ? ends.second->value : -1) << ")"
            << ", sum=" << current_sum << std::endl;

        if (!(ends.first == nullptr && ends.second == nullptr)) {
            if (current_sum < min_sum) {
                min_sum = current_sum;
                toDelete = node;
            }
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