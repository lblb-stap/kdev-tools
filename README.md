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
├── .github/skills/             # VS Code Copilot Agent 技能规范目录（linux-driver-kunit/SKILL.md）
├── kernels/                    # 预编译的 Linux 内核产物（linux-6.9 头文件、配置与 Image.gz，与 gcc-12 严格对齐）
├── dockerfiles/                # 基础编译与运行环境镜像构建文件（kunit/kdev-tools）
├── tools/                      # 核心工具集
│   ├── initrd_arm64.gz         # 基于 BusyBox 1.36.1 制作并内置 /bin/init 引导脚本的根文件系统镜像
│   └── kunit_tools/            # 从 Linux 内核抽离并二次封装的 KUnit 调度、日志解析与覆盖率生成 Python 脚本
└── kdev-demo/                  # 驱动单元测试与覆盖率接入示例 Demo（含条件编译 Makefile 与 KUnit 测试用例）
```



## 🚀 快速开始

### 1. 构建测试容器镜像（首次使用必需）
在项目根目录直接执行 `make build`，构建所需的测试工具链与内核环境容器镜像：

```bash
make build


```

### 2. 本地开发一键自测
在驱动目录（如 `kdev-demo/`）下直接执行 `make test`，自动拉起容器完成编译、QEMU 测试及 HTML 覆盖率报告生成：

```bash
cd kdev-demo
make test

------------start--------------
9p Mount successful
loading ko file ...
[    1.430450] kdev_demo_unit: loading out-of-tree module taints kernel.
[    1.434744] version magic: 0x4232322a
[    1.436154] KTAP version 1
[    1.436223] 1..2
[    1.436399]     KTAP version 1
[    1.436457]     # Subtest: demo
[    1.436739]     # module: kdev_demo_unit
[    1.437004]     1..2
[    1.438490]     ok 1 demo_test_01
[    1.438915]     ok 2 get_user_id_test
[    1.439123] # demo: pass:2 fail:0 skip:0 total:2
[    1.439220] # Totals: pass:2 fail:0 skip:0 total:2
[    1.439331] ok 1 demo
[    1.439452]     KTAP version 1
[    1.439492]     # Subtest: demo2
[    1.439573]     # module: kdev_demo_unit
[    1.439583]     1..2
[    1.440215]     ok 1 demo2_test_01
[    1.440584]     ok 2 get2_user_id_test
[    1.440659] # demo2: pass:2 fail:0 skip:0 total:2
[    1.440712] # Totals: pass:2 fail:0 skip:0 total:2
[    1.440766] ok 2 demo2
[    1.443776] insmod (47) used greatest stack depth: 12080 bytes left
copy gcda file ...
Copying .gcda files to /data/...
------------end--------------
[    4.531885] sysrq: Resetting
[01:08:39] ============================================================
[01:08:39] ==================== demo (2 subtests) =====================
[01:08:39] [PASSED] demo_test_01
[01:08:39] [PASSED] get_user_id_test
[01:08:39] ====================== [PASSED] demo =======================
[01:08:39] ==================== demo2 (2 subtests) ====================
[01:08:39] [PASSED] demo2_test_01
[01:08:39] [PASSED] get2_user_id_test
[01:08:39] ====================== [PASSED] demo2 ======================
[01:08:39] ============================================================
[01:08:39] Testing complete. Ran 4 tests: passed: 4
Capturing coverage data from /work
Subroutine read_intermediate_text redefined at /usr/bin/geninfo line 2637.
Subroutine read_intermediate_json redefined at /usr/bin/geninfo line 2669.
Subroutine intermediate_text_to_info redefined at /usr/bin/geninfo line 2717.
Subroutine intermediate_json_to_info redefined at /usr/bin/geninfo line 2806.
Subroutine get_output_fd redefined at /usr/bin/geninfo line 2886.
Subroutine print_gcov_warnings redefined at /usr/bin/geninfo line 2914.
Subroutine process_intermediate redefined at /usr/bin/geninfo line 2944.
Found gcov version: 12.2.0
Using intermediate gcov format
Using JSON module JSON::XS
Scanning /work for .gcda files ...
Found 3 data files in /work
Processing work/user.gcda
Processing work/demo2_test.gcda
Processing work/demo1_test.gcda
Finished .info-file creation
Reading tracefile raw_coverage.info
Extracting /work/demo1_test.c

Extracting /work/user.c
Extracted 3 files
Writing data to coverage.info
Summary coverage rate:
  lines......: 88.9% (24 of 27 lines)
  functions..: 90.0% (9 of 10 functions)
  branches...: no data found
Reading data file coverage.info
Found 3 entries.
No common filename prefix found!
Writing .css and .png files.
Generating output.
Processing file /work/demo2_test.c
Processing file /work/demo1_test.c
Processing file /work/user.c
Writing directory view page.
Overall coverage rate:
  lines......: 88.9% (24 of 27 lines)
  functions..: 90.0% (9 of 10 functions)
```
代码覆盖率报告生成位置：kdev-demo/coverage_report_* 

### 3. GitLab CI/CD 快速集成
在项目根目录配置 `.gitlab-ci.yml`，直接调用 `make kunit` 即可在容器内无缝执行测试并归档 HTML 覆盖率报告：

```yaml
variables:
  CROSS_COMPILE: "/usr/bin/"

stages:
  - test

test-kunit:
  stage: test
  tags: 
    - docker
  image: kdev-tools/kdev-tools
  script:
    - make kunit

```

### 4. 结果校验
执行结束后可通过终端退出码快速判断状态：

```bash
echo $?
# 0   ：所有单元测试通过，且覆盖率报告生成成功
# 非 0 ：存在失败用例或执行异常（如内核崩溃/超时）
```


---

## 🤖 AI 驱动开发 Skill（VS Code Copilot 自动写测与自愈验证）

本仓库已在 `.github/skills/linux-driver-kunit/SKILL.md` 中内置了 Agent 技能规范，原生支持 **VS Code 自带的 GitHub Copilot Chat（Agent 模式）**。

### 使用方式

1. **在当前仓库直接使用**：
   * 用 **VS Code** 打开本项目，按 `Ctrl + Alt + I`（Mac 为 `Cmd + Ctrl + I`）打开右侧 Chat 面板。
   * 将输入框左下角的模式切换为 **`Agent`**（确保 VS Code 设置中已开启 `chat.useAgentSkills`）。
   * 直接输入需求（也可输入 `/linux-driver-kunit` 显式调用），例如：
     > “帮我在 `kdev-demo/` 下新增一个字符设备 ioctl 参数校验函数，并写好 KUnit 单元测试跑通覆盖率。”
   * Copilot Agent 会自动编写代码、调用集成终端执行 `make test` 拉起 QEMU 验证、解析 `Overall coverage rate` 并在报错时自动修复。

2. **迁移到其他驱动项目**：
   * 只需将本仓库的 `.github/skills/linux-driver-kunit` 文件夹复制到你的目标驱动仓库根目录，用 VS Code 打开即可自动生效。