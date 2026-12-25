---
name: linux-driver-kunit
description: 当在 kdev-tools 框架下编写、修改或重构 Linux 内核驱动代码（arm64 / linux-6.9）时自动触发。指导 AI 编写零侵入 KUnit 单元测试，调用 Docker + QEMU 一键测试流水线，解析 KTAP 日志与 GCOV 覆盖率报告并实现自愈修复。
---

# Linux 内核驱动零侵入测试与自我验证 Skill

本仓库提供基于 Docker、QEMU (arm64)、KUnit 与 GCOV 的离线驱动测试闭环。每次修改驱动源码或新增测试用例后，**必须**按以下流程执行自动化验证，禁止在未通过测试与覆盖率校验前结束任务。

## 1. 环境与结构约定

- **目标架构与内核**：`arm64` / `linux-6.9` / `gcc-12`
- **参考示例**：新增驱动测试前，先读取仓库内 `kdev-demo/` 下的 `Makefile` 与 `*_test.c` 文件，严格遵循其条件编译与零侵入接入方式。
- **核心前提**：确保宿主机已构建基础测试镜像（若未构建，先在仓库根目录执行 `make build`）。

## 2. AI 自我测试与验证工作流

### 第一步：编写零侵入 KUnit 测试用例
1. 不破坏业务驱动核心逻辑，在独立的测试文件（如 `*_test.c`）中定义 `kunit_case` 与 `kunit_suite`。
2. 覆盖正常路径与边界异常路径（空指针、非法参数、资源申请失败、边界溢出等）。
3. 确保驱动目录的 `Makefile` 参照 `kdev-demo/` 配置好 GCOV 插桩参数（`GCOV_PROFILE := y`）与测试模块构建规则。

### 第二步：执行容器化 QEMU + KUnit 一键测试
进入目标驱动目录（例如 `cd kdev-demo` 或你的驱动目录），运行测试并检查退出码：

```bash
make test
echo "EXIT_CODE=\$?"
```

### 第三步：解析运行输出与校验指标
必须同时检查以下四项结果，全部满足才算通过：

1. **进程退出码**：`EXIT_CODE` 必须为 `0`（非 `0` 表示编译失败、用例失败、QEMU 挂起超时或内核崩溃）。
2. **KTAP 测试结果**：确认控制台输出中所有测试套件均为 `[PASSED]`，且无 `Kernel panic`、`Oops`、`BUG:`、`WARNING:` 栈信息。
3. **GCOV 覆盖率统计**：从日志末尾提取 `Overall coverage rate`（包括 `lines` 与 `functions` 百分比），并确认生成了 `coverage_report_*` 目录。
4. **漏测分支检查**：若新增或修改的核心代码存在未覆盖行/分支，**必须补充对应的 KUnit 测试用例**并重新执行 `make test`。

## 3. 失败自愈闭环（最多 3 轮）

若 `make test` 返回非 0 状态码或存在失败用例：
1. **定位错误类型**：
   - **编译错误**：检查头文件路径、内核 API 签名（对齐 `linux-6.9`）或 `Makefile` 模块配置。
   - **内核崩溃（Oops / Panic）**：根据串口打印的调用栈定位空指针、越界或锁问题。
   - **KUnit 断言失败**：对比 `EXPECT` / `ASSERT` 失败行号，判断是驱动代码实现 Bug 还是测试预期错误。
2. **修复并回归**：修改代码后重新执行 `make test`，直至全部测试 `[PASSED]` 且退出码为 `0`。

## 4. 任务完成汇报格式

向用户交付结果时，需附带以下验证摘要：
- **改动文件**：修改的驱动源码与测试文件列表。
- **测试通过情况**：通过的测试套件与用例总数（如 `Ran X tests: passed: X`）。
- **代码覆盖率**：本次测试的 `lines` 与 `functions` 覆盖率及报告路径（`coverage_report_*`）。
