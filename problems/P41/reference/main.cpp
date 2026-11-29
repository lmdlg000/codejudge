// P41 继承链轨迹 —— 课程笔记第 9/10 章 构造析构顺序与虚析构
// Person -> Staff -> Faculty 三层；构造按基类先派生后，析构逆序（虚析构）。
#include <bits/stdc++.h>
using namespace std;
struct Person { Person() { cout << "PC "; } virtual ~Person() { cout << "PD "; } virtual void act() { cout << "PA "; } };
struct Staff : Person { Staff() { cout << "SC "; } ~Staff() override { cout << "SD "; } void act() override { cout << "SA "; } };
struct Faculty : Staff { Faculty() { cout << "FC "; } ~Faculty() override { cout << "FD "; } void act() override { cout << "FA "; } };
int main() {
    int n; if (!(cin >> n)) return 0;
    vector<Person*> v;
    for (int i = 0; i < n; ++i) {
        string op; cin >> op;
        if (op == "NEW") { char t; cin >> t;
            if (t == 'P') v.push_back(new Person());
            else if (t == 'S') v.push_back(new Staff());
            else v.push_back(new Faculty());
        } else if (op == "ACT") {
            for (auto p : v) p->act();
            cout << '\n';
        } else if (op == "DEL") {
            for (auto p : v) delete p;
            v.clear();
            cout << '\n';
        }
    }
    return 0;
}
