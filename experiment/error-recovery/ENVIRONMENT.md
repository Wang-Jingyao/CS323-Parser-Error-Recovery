# 实验环境

| 项目 | 配置 |
|---|---|
| 系统 | Debian Linux x86_64 |
| 内核 | 6.12.41+deb13-amd64 |
| Java / javac | OpenJDK 21.0.8 |
| Java 编译目标 | 17（--release 17） |
| ANTLR | 4.13.2 |
| Python | 3.13.5 |
| 实验日期 | 2026-11-25 |

## 文法来源

SPL 文法来自 CS323-Compilers-2026F-Projects 的 project4 分支，提交标识为 `7a43315441ad9b2e143ed1d909a1ab6dc6acdef5`。实验使用的文法副本保存在 grammar/。

| 文件 | SHA-256 |
|---|---|
| Splc.g4 | 7365c5d235e5383a8881a3fd517bb870469b6f0cc6523aea66ce5100007e23e0 |
| SplLexer.g4 | ba4aed83a9487ea3bf2659956e71688dcb33442cee24929481b168677a3fd383 |
| antlr-4.13.2-complete.jar | eae2dfa119a64327444672aff63e9ec35a20180dc5b8090b7a6ab85125df4d76 |

构建脚本先生成 Lexer，再以其 Token 定义生成 Parser，统一使用 generated 包，并在 build/classes 中编译。环境原始记录见 results/environment.txt。
