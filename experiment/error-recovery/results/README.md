# 实验结果索引

## 主实验数据

| 文件或目录 | 内容 |
|---|---|
| [raw_results.csv](raw_results.csv) | 20 个非法输入 × 2 策略，共 40 条记录 |
| [diagnostics.csv](diagnostics.csv) | 34 条 Parser 诊断，Lexer 诊断为零 |
| [summary.csv](summary.csv) | 五类错误 × 两策略的分类统计 |
| [localization.csv](localization.csv) | 每条诊断距标注错误行的距离 |
| [comparison.md](comparison.md) | 脚本生成的简表 |
| examples/ | 主实验完整或部分解析树，路径由 raw_results.csv 引用 |
| run_journal.csv | 逐次落盘的运行记录，包含失败记录机制 |

## 验证与复现证据

control_results.csv 记录 40 次合法对照，smoke_results.csv 记录 4 次冒烟测试；其树和诊断分别位于 controls/、smoke/。first_run_raw.csv 保存首次主实验结果用于对照。execution.log 为最近一轮命令和进程输出；build.log 为独立构建日志。

environment.txt 保存运行环境、来源版本、初始 Git 状态和依赖哈希。original-build.log、original-smoke.log 是原项目源码隔离编译及运行证据。final_git_status.txt 是当时的状态记录。

reproduction.log、completeness_rerun.log、verification.txt、completeness_checks.txt 和 failure_recording_test.log 为此前复现与核查记录。file_inventory.txt 是历史文件清单。

## 使用约定

完整复现会更新部分运行输出；只读检查使用 `python3 ../scripts/verify.py`。
