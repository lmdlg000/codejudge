// P39 员工索引表 —— 课程笔记第 11 章 §11.13 STL map 索引表 / 按工资排序
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; if (!(cin >> n)) return 0;
    map<string, int> mp;
    for (int i = 0; i < n; ++i) { string nm; int sal; cin >> nm >> sal; mp[nm] = sal; }
    int m; if (!(cin >> m)) return 0;
    for (int i = 0; i < m; ++i) {
        string op; cin >> op;
        if (op == "Q") {
            string nm; cin >> nm;
            auto it = mp.find(nm);
            if (it == mp.end()) cout << "None\n"; else cout << it->second << '\n';
        } else if (op == "SORT" || op == "BYNAME") {
            vector<pair<string,int>> v(mp.begin(), mp.end());
            if (op == "BYNAME") {
                // map 默认已按姓名升序
            } else {
                sort(v.begin(), v.end(), [](const pair<string,int>& a, const pair<string,int>& b) {
                    if (a.second != b.second) return a.second < b.second;
                    return a.first < b.first;
                });
            }
            cout << v.size() << '\n';
            for (auto &p : v) cout << p.first << ' ' << p.second << '\n';
        }
    }
    return 0;
}
