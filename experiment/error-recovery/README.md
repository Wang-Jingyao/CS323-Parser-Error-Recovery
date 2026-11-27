# 实验说明

## 运行

在本目录执行：

```sh
bash scripts/run_all.sh
```

该脚本依次构建 Parser、执行四次冒烟测试、四十次合法对照和四十次主实验，最后生成分类统计。运行输出写入 `results/`。

其他命令：

```sh
bash scripts/build.sh                         # 仅构建
python3 scripts/verify.py                     # 核验现有数据
python3 scripts/check_failure_recording.py    # 验证进程失败记录机制
```

## 实现

`grammar/SplLexer.g4` 与 `grammar/Splc.g4` 定义词法及语法规则。`src/RecoveryExperiment.java` 为每次运行创建独立 Lexer、TokenStream 和 Parser，通过 `setErrorHandler` 选择策略并调用 `Splc.program()`。入口规则显式包含 EOF。Lexer 与 Parser 使用独立错误监听器。

`scripts/run.py` 管理输入、合法对照、策略执行和结果保存；`scripts/analyze.py` 计算定位与分类统计。进程失败记录为异常状态，尚未观测的指标使用 unknown。

## 指标

- **解析行为**：分别记录正常返回、取消以及解析器游标到达 EOF。
- **错误定位**：诊断行与最近人工标注错误行的距离不超过 1 行，视为位于错误附近。列号保存但不评分。
- **后续结构保留**：要求存在完整的 sentinel 函数上下文，其 Token 文本为 `intsentinel(){return777;}`，且子树无 ErrorNode 或识别异常。
- **诊断数量**：Lexer 与 Parser 分别统计。Bail 取消可能不产生监听器消息。

EOF 不等同于结构恢复成功；函数保留率不代表全部语句或语义正确性。

## 数据文件

| 路径 | 内容 |
|---|---|
| manifest.csv | 20 个非法用例的类别、错误位置及合法对照 |
| results/raw_results.csv | 40 条主实验记录 |
| results/diagnostics.csv | 逐条诊断来源、位置与消息 |
| results/summary.csv | 按错误类别和策略汇总 |
| results/localization.csv | 诊断与标注错误行的距离 |
| results/examples/ | 主实验完整或部分 Parse Tree |
| results/control_results.csv | 合法对照结果 |
| results/smoke_results.csv | 冒烟测试结果 |
| results/execution.log | 运行命令及输出 |

环境与文法来源见 [ENVIRONMENT.md](ENVIRONMENT.md)。
