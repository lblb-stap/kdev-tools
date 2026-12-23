# Linux 驱动零侵入单元测试与代码覆盖率框架

## 📖 项目简介

本项目基于 Linux 内核原生的 **KUnit** 单元测试框架与 **GCOV** 代码覆盖率机制进行抽离与二次封装，旨在为第三方内核驱动提供一套**零侵入、自动化、轻量级**的离线测试与覆盖率统计方案。

无需修改业务驱动核心代码，即可快速接入现有工程，在隔离的虚拟化环境中完成驱动测试与覆盖率报告生成。

* **支持的架构**：`arm64`（基于 `qemu-system-aarch64`）
* **支持的测试环境**：`linux-6.9`、`gcc-12`

---

## ⚙️ 核心实现思路（KUnit + QEMU + GCOV）

整个测试流水线通过 **Docker 统一编译环境 + QEMU 轻量虚拟化隔离 + Python 自动化调度解析** 闭环实现：

```text
[ 宿主机 / Docker 构建环境 ]
   ├── 1. 编译期：注入 KUnit 测试用例与 GCOV 插桩参数，生成测试模块 (.ko) 与图谱 (.gcno)
   ▼
[ QEMU (arm64) + initrd.gz 隔离运行环境 ]
   ├── 2. 启动期：加载内核与 initrd.gz（基于 BusyBox 1.36.1）根文件系统，通过 virtio-9p 挂载项目目录
   ├── 3. 执行期：/bin/init 自动挂载 debugfs、加载驱动触发 KUnit 测试（输出标准 KTAP 日志）
   ├── 4. 回收期：自动提取 /sys/kernel/debug/gcov 下的运行时数据 (.gcda) 回写至项目目录
   ├── 5. 退出期：测试完成或异常崩溃后自动关闭 QEMU 虚拟机
   ▼
[ Python 自动化调度与解析引擎 ]
   ├── 6. 解析与报告：捕获串口输出解析测试结果（analysis_result），配对 .gcno/.gcda 生成 HTML 覆盖率报告
   └── 7. 状态返回：通过标准进程退出码（echo $?，0 为成功，非 0 为失败）无缝对接 CI/CD 流水线
```

### 关键执行流程

1. **构建测试载体与根文件系统**：
   基于 `busybox-1.36.1.tar.bz2` 编译生成精简根文件系统（rootfs），内置自动化引导程序 `/bin/init` 并打包为 `initrd.gz`；驱动侧在测试模式下编译生成带 GCOV 插桩的 `.ko` 模块及 `.gcno` 文件。
2. **启动 QEMU 隔离运行**：
   Python 调度器启动 `qemu-system-aarch64`，传递内核镜像（`Image.gz`）、`initrd.gz` 及 `9p` 共享目录参数，虚拟机启动后自动执行 `/bin/init`。
3. **驱动测试与数据导出**：
   `/bin/init` 挂载 `debugfs`（`/sys/kernel/debug`）与共享目录后，通过 `insmod` 加载驱动触发 KUnit 用例，测试日志经由串口输出至控制台；随后在卸载模块前，自动将 `/sys/kernel/debug/gcov` 下生成的 `.gcda` 覆盖率文件流式导出回项目目录。
4. **自动关闭虚拟机**：
   执行完毕（或触发内核异常崩溃后）自动终止 QEMU 实例，释放资源。
5. **结果解析与报告生成**：
   Python 端（`analysis_result`）实时截取控制台输出并解析 KTAP 测试结果：
   * 若存在用例失败或解析异常，进程直接以非零状态码退出（可通过 `echo $?` 判断，便于集成自动化流水线）。
   * 若测试全部通过且检测到 `.gcda` 文件，自动调用 `lcov` / `genhtml` 过滤内核头文件并生成带时间戳的 HTML 覆盖率报告。

---

## 📁 目录结构

```text
.
├── kernels/                    # 预编译的 Linux 内核产物（linux-6.9 头文件、配置与 Image.gz，与 gcc-12 严格对齐）
├── dockerfiles/                # 基础编译与运行环境镜像构建文件（kunit/kdev-tools）
├── tools/                      # 核心工具集
│   ├── busybox-1.36.1.tar.bz2  # 用于构建极简测试根文件系统（rootfs）的 BusyBox 源码包
│   ├── initrd_arm64.gz         # 基于 BusyBox 1.36.1 制作并内置 /bin/init 引导脚本的根文件系统镜像
│   └── kunit_tools/            # 从 Linux 内核抽离并二次封装的 KUnit 调度、日志解析与覆盖率生成 Python 脚本
└── kunit-demo/                 # 驱动单元测试与覆盖率接入示例 Demo（含条件编译 Makefile 与 KUnit 测试用例）
```

---


## 🚀 快速开始

### 1. 构建测试容器镜像（首次使用必需）
在项目根目录直接执行 `make build`，构建所需的测试工具链与内核环境容器镜像：

```bash
make build
```

### 2. 本地开发一键自测
在驱动目录（如 `kunit-demo/`）下直接执行 `make test`，自动拉起容器完成编译、QEMU 测试及 HTML 覆盖率报告生成：

```bash
cd kunit-demo
make test
```

### 3. GitLab CI/CD 快速集成
在项目根目录配置 `.gitlab-ci.yml`，直接调用 `make kunit` 即可在容器内无缝执行测试并归档 HTML 覆盖率报告：

```yaml
stages:
  - test

driver_kunit_test:
  stage: test
  image: kunit/kdev-tools:latest
  script:
    - cd kunit-demo
    - make kunit
  artifacts:
    when: always
    paths:
      - kunit-demo/coverage_report_*/
    expire_in: 7 days
```

### 4. 结果校验
执行结束后可通过终端退出码快速判断状态：

```bash
echo \$?
# 0   ：所有单元测试通过，且覆盖率报告生成成功
# 非 0 ：存在失败用例或执行异常（如内核崩溃/超时）
```