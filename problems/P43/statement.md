# P43 Pair 模板

> 难度：中等 · 计分：OI · **C++ 语言题**，单文件提交（main.cpp） · 构建：g++ -O2 -std=c++17 · 时限 1000ms / 256MB

> 题源：课程笔记 · 第 9 章 §9.4 类模板 Pair<T>。本题题面自包含，无需查阅原笔记。

## 题目背景

第 9 章 §9.4 类模板 Pair<T> 是这门课的核心考点。本题把它设计成指令驱动的单文件程序：读入一组操作，按规则输出结果。读懂下面的输入输出约定即可作答。

## 输入格式

第一行类型名 int 或 string；第二行指令数 n；随后 n 行指令：
S1 v 设置 first；S2 v 设置 second；SWAP 交换两值；G1 输出 first；G2 输出 second；OUT 输出 Pair(first, second)；CHAIN x y 用 set_first(x).set_second(y) 链式设置。
初始 first/second 为 int 的 0 或 string 的空串。

## 输出格式

G1/G2 输出一行值；OUT 输出一行 `Pair(first, second)`（逗号后一个空格）；其余指令无输出。

## 样例输入

```
int
5
S1 3
S2 7
SWAP
G1
OUT
```

## 样例输出

```
7
Pair(7, 3)
```

## 样例输入 2

```
string
4
S1 hello
S2 world
CHAIN foo bar
OUT
```

## 样例输出 2

```
Pair(foo, bar)
```

## 数据范围

- 指令数 n ≤ 200，字符串长度 ≤ 50
- 判题采用 trim 比对：忽略行末与整体首尾空白，行内空格敏感。

## 思路提示

按输入格式逐条读入指令并输出结果。参考实现见 reference/main.cpp，注意 类模板的成员函数定义必须与声明放在同一文件（模板定义在头文件可见）。

## 常见错误

1. 类模板的成员函数定义必须与声明放在同一文件（模板定义在头文件可见）
2. set_first/set_second 返回 Pair<T>& 支持链式调用
3. operator<< 作为自由函数模板，须用 template<class U> 且友元声明配对
