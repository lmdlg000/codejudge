// P40 类型转换实验 —— 课程笔记第 3 章 §3.3 强制类型转换
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; if (!(cin >> n)) return 0;
    for (int i = 0; i < n; ++i) {
        string op; cin >> op;
        if (op == "C2I") { char c; cin >> c; cout << (int)c << '\n'; }
        else if (op == "I2C") { int x; cin >> x; cout << (int)(char)x << '\n'; }
        else if (op == "U2I") { unsigned long long u; cin >> u; unsigned int ui = (unsigned int)u; cout << (int)ui << '\n'; }
        else if (op == "DIV") { int a, b; cin >> a >> b; cout << a / b << '\n'; }
        else if (op == "FCAST") { int a, b; cin >> a >> b; cout << fixed << setprecision(3) << (double)a / b << '\n'; cout.unsetf(ios::fixed); }
        else if (op == "SZ") { string t; cin >> t;
            if (t == "char") cout << sizeof(char) << '\n';
            else if (t == "int") cout << sizeof(int) << '\n';
            else if (t == "long") cout << sizeof(long long) << '\n';
            else if (t == "double") cout << sizeof(double) << '\n';
        }
    }
    return 0;
}
