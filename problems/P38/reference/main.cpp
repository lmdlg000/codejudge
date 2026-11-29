// P38 句子词频统计 —— 课程笔记第 8 章 §8.13/§8.14 string 与 stringstream
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; if (!(cin >> n)) return 0;
    string line; getline(cin, line); // 吃掉行尾换行
    for (int k = 0; k < n; ++k) {
        getline(cin, line);
        stringstream ss(line);
        string w, best;
        int cnt = 0, alnum = 0;
        while (ss >> w) {
            ++cnt;
            if (w.size() > best.size()) best = w; // 等长取最先出现
            for (unsigned char ch : w) if (isalpha(ch) || isdigit(ch)) ++alnum;
        }
        cout << cnt << ' ' << best << ' ' << alnum << '\n';
    }
    return 0;
}
