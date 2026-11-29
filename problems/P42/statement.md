# P42 手写字符串类

> 难度：困难 · 计分：OI · **C++ 语言题**，单文件提交（main.cpp） · 构建：g++ -O2 -std=c++17 · 时限 1000ms / 256MB

> 题源：课程笔记 · 第 7 章 §7.11 XString 手写一个 string。本题题面自包含，无需查阅原笔记。

## 题目背景

第 7 章 §7.11 XString 手写一个 string 是这门课的核心考点。本题把它设计成指令驱动的单文件程序：读入一组操作，按规则输出结果。读懂下面的输入输出约定即可作答。

## 输入格式

第一行指令数 n；随后 n 行指令，变量 a/b/c（初始空串）：
NEW x s 用字符串 s 构造；COPY dst src 拷贝构造；ASSIGN dst src 赋值（含自赋值）；CAT dst s 追加字面量 s；PLUS dst a b 令 dst=a+b；EQ a b 输出两串是否相等（1/0）；SETIDX a k c 把第 k 个字符改为 c；OUT a 输出字符串。
字符串 s 不含空格。

## 输出格式

EQ 输出一行 1 或 0；OUT 输出一行字符串内容（空串输出空行）；其余指令无输出。COPY 后修改副本不应影响原串（深拷贝）。

## 样例输入

```
6
NEW a hello
COPY b a
SETIDX b 0 H
OUT a
OUT b
EQ a b
```

## 样例输出

```
hello
Hello
0
```

## 样例输入 2

```
4
NEW a abc
CAT a def
OUT a
EQ a a
```

## 样例输出 2

```
abcdef
1
```

## 数据范围

- 指令数 n ≤ 200，字符串长度 ≤ 100
- 判题采用 trim 比对：忽略行末与整体首尾空白，行内空格敏感。

## 思路提示

按输入格式逐条读入指令并输出结果。参考实现见 reference/main.cpp，注意 资源三件套：析构 delete[]、拷贝构造深拷贝、operator= 自赋值保护。

## 常见错误

1. 资源三件套：析构 delete[]、拷贝构造深拷贝、operator= 自赋值保护
2. operator+= 先分配新内存、再拷贝、最后释放旧内存；operator+ 复用 +=
3. operator[] 返回 char& 支持写入；字面量到 XString 的隐式转换由单参构造完成
