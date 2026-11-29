// P42 手写字符串类 —— 课程笔记第 7 章 §7.11 XString 手写一个 string
// char* 资源三件套 + 深拷贝 + += 隐式转换 + [] 返回 char&。
#include <bits/stdc++.h>
using namespace std;
struct XString {
    char* p; size_t len;
    XString(const char* s = "") { len = strlen(s); p = new char[len+1]; strcpy(p, s); }
    XString(const XString& o) { len = o.len; p = new char[len+1]; strcpy(p, o.p); }
    XString& operator=(const XString& o) { if (this != &o) { delete[] p; len = o.len; p = new char[len+1]; strcpy(p, o.p); } return *this; }
    XString& operator+=(const XString& o) { char* q = new char[len+o.len+1]; strcpy(q, p); strcat(q, o.p); delete[] p; p = q; len += o.len; return *this; }
    XString operator+(const XString& o) const { XString t(*this); t += o; return t; }
    bool operator==(const XString& o) const { return strcmp(p, o.p) == 0; }
    char& operator[](size_t i) { return p[i]; }
    ~XString() { delete[] p; }
    friend ostream& operator<<(ostream& os, const XString& x) { return os << x.p; }
};
int main() {
    int n; if (!(cin >> n)) return 0;
    XString v[3]; // a,b,c 初始空串
    auto idx = [](char ch) { return ch=='a'?0:(ch=='b'?1:2); };
    for (int i = 0; i < n; ++i) {
        string op; cin >> op;
        if (op == "NEW") { char x; string s; cin >> x >> s; v[idx(x)] = XString(s.c_str()); }
        else if (op == "COPY") { char d, s; cin >> d >> s; v[idx(d)] = XString(v[idx(s)]); }
        else if (op == "ASSIGN") { char d, s; cin >> d >> s; v[idx(d)] = v[idx(s)]; }
        else if (op == "CAT") { char d; string s; cin >> d >> s; v[idx(d)] += XString(s.c_str()); }
        else if (op == "PLUS") { char d, a, b; cin >> d >> a >> b; v[idx(d)] = v[idx(a)] + v[idx(b)]; }
        else if (op == "EQ") { char a, b; cin >> a >> b; cout << (v[idx(a)] == v[idx(b)] ? 1 : 0) << '\n'; }
        else if (op == "SETIDX") { char a; int k; char c; cin >> a >> k >> c; v[idx(a)][k] = c; }
        else if (op == "OUT") { char a; cin >> a; cout << v[idx(a)] << '\n'; }
    }
    return 0;
}
