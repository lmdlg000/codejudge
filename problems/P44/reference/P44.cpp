// 参考实现来源：google-deepmind/gemini_icpc2025 a.cpp（Copyright 2025 Google LLC, Apache-2.0）
// 按本地提交契约整理：单文件 main.cpp，读取 n 与 n 行左右儿子，输出最小/最大字典序排列。
#include <bits/stdc++.h>
using namespace std;

int N;
struct Node {
    int L = 0, R = 0, P = 0;
};
vector<Node> initial_tree;

vector<int> find_candidates(const vector<Node>& tree, int root) {
    if (root == 0) return {};
    int vk = 0;
    int curr = root;
    while (curr != 0) {
        if (tree[curr].R == 0) {
            vk = curr;
            break;
        }
        curr = tree[curr].L;
    }
    if (vk == 0) return {};
    vector<int> candidates;
    candidates.push_back(vk);
    int child = tree[vk].L;
    if (child != 0 && tree[child].L == 0 && tree[child].R == 0) {
        candidates.push_back(child);
    }
    return candidates;
}

int reverse_insertion(vector<Node>& tree, int x, int root) {
    int w = tree[x].L;
    int px = tree[x].P;
    if (px == 0) {
        root = w;
        if (w != 0) tree[w].P = 0;
    } else {
        tree[px].L = w;
        if (w != 0) tree[w].P = px;
    }
    tree[x].L = tree[x].R = tree[x].P = 0;
    int curr = px;
    while (curr != 0) {
        swap(tree[curr].L, tree[curr].R);
        curr = tree[curr].P;
    }
    return root;
}

vector<int> find_permutation(int strategy) {
    vector<Node> tree = initial_tree;
    int root = (N > 0) ? 1 : 0;
    vector<int> reversed_P;
    for (int i = 0; i < N; ++i) {
        vector<int> candidates = find_candidates(tree, root);
        if (candidates.empty()) return {};
        int x = candidates[0];
        for (int c : candidates) {
            if ((strategy == 0 && c > x) || (strategy == 1 && c < x)) x = c;
        }
        reversed_P.push_back(x);
        root = reverse_insertion(tree, x, root);
    }
    reverse(reversed_P.begin(), reversed_P.end());
    return reversed_P;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);
    if (!(cin >> N)) return 0;
    initial_tree.resize(N + 1);
    for (int i = 1; i <= N; ++i) {
        int l, r;
        cin >> l >> r;
        initial_tree[i].L = l;
        initial_tree[i].R = r;
        if (l != 0) initial_tree[l].P = i;
        if (r != 0) initial_tree[r].P = i;
    }
    vector<int> min_P = find_permutation(0);
    if (min_P.empty()) {
        cout << "impossible\n";
        return 0;
    }
    vector<int> max_P = find_permutation(1);
    for (int i = 0; i < N; ++i) cout << min_P[i] << (i == N - 1 ? "" : " ");
    cout << '\n';
    for (int i = 0; i < N; ++i) cout << max_P[i] << (i == N - 1 ? "" : " ");
    cout << '\n';
    return 0;
}
