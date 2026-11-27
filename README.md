# SPL Parser Error Recovery

CS323 Research Report 配套实验：在相同 SPL 文法和输入下，比较 ANTLR 4 的 `DefaultErrorStrategy` 与 `BailErrorStrategy`，评价解析继续执行、错误定位和后续有效结构保留情况。

## 环境

- OpenJDK 21.0.8，编译目标 Java 17
- ANTLR 4.13.2（`libs/` 中提供）
- Python 3.13.5
- Linux / Bash

## 复现

在仓库根目录运行：

```sh
bash experiment/error-recovery/scripts/run_all.sh
```

该命令编译文法和实验驱动，执行冒烟测试、合法对照及主实验，并生成 CSV、诊断日志和 Parse Tree。重新执行将更新实验输出。

核验已保存的结果：

```sh
python3 experiment/error-recovery/scripts/verify.py
```

## 目录

| 路径（相对于 experiment/error-recovery/） | 内容 |
|---|---|
| grammar/ | SPL Lexer 与 Parser 文法 |
| libs/ | ANTLR 依赖 |
| src/ | Java 实验驱动 |
| scripts/ | 构建、运行、统计与核验脚本 |
| testcases/ | 合法对照与非法输入 |
| manifest.csv | 用例类别、变更描述与错误行标注 |
| results/ | 原始数据、诊断、统计与语法树 |
| ENVIRONMENT.md | 环境与文法来源 |

## 实验与结果

测试集包含五类错误，每类 4 个样例：Missing Tokens、Extra Tokens、Invalid Expressions、Unmatched Delimiters、Multiple Independent Errors。每个非法输入分别使用两种策略解析，产生 40 条主实验记录；另有 40 条合法对照记录和 4 条冒烟测试记录。

| 策略 | 到达 EOF | 保留后续函数 | Parser 诊断数 |
|---|---:|---:|---:|
| DefaultErrorStrategy | 20/20 | 19/20 | 28 |
| BailErrorStrategy | 0/20 | 0/20 | 6 |

后续结构指标检测 Parse Tree 中完整且无错误节点的 `sentinel` 函数。Bail 的取消事件与监听器诊断分别计数。详细指标及文件说明见[实验说明](experiment/error-recovery/README.md)。
