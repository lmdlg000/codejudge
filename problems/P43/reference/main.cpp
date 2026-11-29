// P43 Pair 模板 —— 课程笔记第 9 章 §9.4 类模板 Pair<T>
#include <bits/stdc++.h>
using namespace std;
template <class T>
class Pair {
    T first, second;
public:
    Pair() : first(), second() {}
    Pair<T>& set_first(const T& v) { first = v; return *this; }
    Pair<T>& set_second(const T& v) { second = v; return *this; }
    T get_first() const { return first; }
    T get_second() const { return second; }
    void swap() { T t = first; first = second; second = t; }
    template <class U> friend ostream& operator<<(ostream&, const Pair<U>&);
};
template <class U> ostream& operator<<(ostream& os, const Pair<U>& p) {
    return os << "Pair(" << p.first << ", " << p.second << ")";
}
int main() {
    string typ; if (!(cin >> typ)) return 0;
    int n; cin >> n;
    if (typ == "int") {
        Pair<int> p;
        for (int i = 0; i < n; ++i) {
            string op; cin >> op;
            if (op=="S1") { int x; cin >> x; p.set_first(x); }
            else if (op=="S2") { int x; cin >> x; p.set_second(x); }
            else if (op=="SWAP") p.swap();
            else if (op=="G1") cout << p.get_first() << '\n';
            else if (op=="G2") cout << p.get_second() << '\n';
            else if (op=="OUT") cout << p << '\n';
            else if (op=="CHAIN") { int x,y; cin >> x >> y; p.set_first(x).set_second(y); }
        }
    } else {
        Pair<string> p;
        for (int i = 0; i < n; ++i) {
            string op; cin >> op;
            if (op=="S1") { string x; cin >> x; p.set_first(x); }
            else if (op=="S2") { string x; cin >> x; p.set_second(x); }
            else if (op=="SWAP") p.swap();
            else if (op=="G1") cout << p.get_first() << '\n';
            else if (op=="G2") cout << p.get_second() << '\n';
            else if (op=="OUT") cout << p << '\n';
            else if (op=="CHAIN") { string x,y; cin >> x >> y; p.set_first(x).set_second(y); }
        }
    }
    return 0;
}
