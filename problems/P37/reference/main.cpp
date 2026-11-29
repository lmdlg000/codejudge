// P37 复数计算器 —— 课程笔记第 6 章 §6.7 运算符重载
// 指令驱动：变量 a/b/c 初始 0+0i；复数输出为 "实部 虚部"（空格分隔）。
#include <bits/stdc++.h>
using namespace std;
struct Complex {
    int re, im;
    Complex(int r = 0, int i = 0) : re(r), im(i) {}
    Complex& operator+=(const Complex& o) { re += o.re; im += o.im; return *this; }
    Complex& operator=(const Complex& o) { if (this != &o) { re = o.re; im = o.im; } return *this; }
    Complex operator+(const Complex& o) const { return Complex(re + o.re, im + o.im); }
    Complex& operator++() { ++re; ++im; return *this; }        // 前置
    Complex operator++(int) { Complex t = *this; ++re; ++im; return t; } // 后置
};
static void out(const Complex& x) { cout << x.re << ' ' << x.im << '\n'; }
int main() {
    int n; if (!(cin >> n)) return 0;
    Complex v[3]; // a,b,c
    auto idx = [](char ch) { return ch == 'a' ? 0 : (ch == 'b' ? 1 : 2); };
    for (int k = 0; k < n; ++k) {
        string op; cin >> op;
        if (op == "SET") { char x; int p, q; cin >> x >> p >> q; v[idx(x)] = Complex(p, q); }
        else if (op == "ADD") { char x, y; cin >> x >> y; v[idx(x)] = v[idx(x)] + v[idx(y)]; out(v[idx(x)]); }
        else if (op == "PLUSEQ") { char x, y; cin >> x >> y; v[idx(x)] += v[idx(y)]; out(v[idx(x)]); }
        else if (op == "ASSIGN") { char x, y; cin >> x >> y; v[idx(x)] = v[idx(y)]; out(v[idx(x)]); }
        else if (op == "PREINC") { char x; cin >> x; ++v[idx(x)]; out(v[idx(x)]); }
        else if (op == "POSTINC") { char x; cin >> x; Complex t = v[idx(x)]++; out(t); out(v[idx(x)]); }
        else if (op == "OUT") { char x; cin >> x; out(v[idx(x)]); }
    }
    return 0;
}
