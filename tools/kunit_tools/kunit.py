#!/bin/env python3

import argparse
import os
import re
from datetime import datetime
import sys
from enum import Enum, auto
import threading
import subprocess
import utils
import parser
import glob
from typing import Iterable, List, Optional, Sequence, Tuple, Iterator



def get_qemu_process(arch,kdir,file) -> subprocess.Popen:
      
      kernel_dir = os.getenv(kdir,"None") #LINUX_6_9
      
      if arch == 'aarch64':
            machine_args = ['-M', 'virt', '-cpu', 'cortex-a57']
            kernel_img = f'{kernel_dir}/arch/arm64/boot/Image.gz'
            append = "rdinit=/bin/init console=ttyAMA0 earlycon"
            serial_args = ['-nographic']
      else:
            machine_args = ['-nodefaults']
            kernel_img = f'{kernel_dir}/arch/x86/boot/bzImage'
            console_dev = 'ttyS0'
            rdinit_path = '/sbin/init'
            serial_args = ['-nographic', '-serial', 'stdio']

      command = [
      f'qemu-system-{arch}',
      *machine_args,
      '-m', '1024M',
      '-kernel', kernel_img,
      '-append', f'{append} DEBUG=0 KUNIT_MODULE={file} oops=panic panic=1',
      '-initrd', '/tools/initrd/initrd_arm64.gz',
      '-fsdev', f'local,security_model=none,id=fsdev9p,path={os.getcwd()}',
      '-device', 'virtio-9p-pci,fsdev=fsdev9p,mount_tag=hostshare',
      '-no-reboot',
      *serial_args,
      ]
      print(f"command: {command}")

      return subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,   # 改为 DEVNULL，防止 QEMU 串口挂起等待输入
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,                  # 开启行缓冲，有换行符立刻吐出，不攒批
            errors='backslashreplace'
      )


def run_qemu_and_get_output(arch: str, kdir: str, file: str, timeout: int = 60) -> str:
    proc = get_qemu_process(arch, kdir, file)
    output_lines = []
    is_timeout = False

    def _kill_on_timeout():
        nonlocal is_timeout
        is_timeout = True
        proc.kill()

    timer = threading.Timer(timeout, _kill_on_timeout)
    timer.start()

    try:
        for line in proc.stdout:
            print(line, end='', flush=True)
            output_lines.append(line)
        proc.wait()
    finally:
        timer.cancel()
        if proc.stdout:
            proc.stdout.close()

    full_output = "".join(output_lines)
    if is_timeout:
        raise TimeoutError(f"QEMU 执行超过 {timeout} 秒被强制终止。\n已捕获输出:\n{full_output}")

    return full_output
      
def run_kernel(cli_args: argparse.Namespace):
      return run_qemu_and_get_output(cli_args.arch,cli_args.kdir,cli_args.file,60)

def make_module(cli_args: argparse.Namespace):
      kernel_dir = os.getenv(cli_args.kdir,"None")
      make_shell = f"make -j {os.cpu_count()} KDIR={kernel_dir} MAKETYPE=unit"
      return subprocess.call(make_shell,shell=True)


def source_profile():
      proc = subprocess.Popen(["bash", "-c", "source /etc/profile && env"],stdout=subprocess.PIPE)
      for line in proc.stdout:
            (key, _, value) = line.decode().partition("=")
            os.environ[key] = value.rstrip("\n")
      proc.communicate()
      
def analysis_result(context):
      test = parser.parse_run_tests(context)
      if test.status != parser.TestStatus.SUCCESS:
            if test.status == parser.TestStatus.FAILURE_TO_PARSE_TESTS:
                  for line in utils.extract_result(context):
                        print(f">> {line}")
            sys.exit(1)

      gcda_files = glob.glob("*.gcda")
      if gcda_files:
            cwd = os.getcwd()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_dir = os.path.join(cwd, f"coverage_report_{timestamp}")
            try:
                  # 1. 采集覆盖率数据
                  subprocess.run(["lcov", "-c", "-d", cwd, "-o", "raw_coverage.info"], check=True)
                  # 2. 仅保留当前模块目录源码，剔除内核头文件统计
                  subprocess.run(["lcov", "-e", "raw_coverage.info", f"{cwd}/*", "-o", "coverage.info"], check=True)
                  # 3. 生成 HTML 报告
                  subprocess.run(["genhtml", "coverage.info", "-o", report_dir], check=True)
            except subprocess.CalledProcessError as e:
                  print(f"fail: {e}", file=sys.stderr)
            
def run_handler(cli_args: argparse.Namespace):

      #  编译ko 文件
      rc = make_module(cli_args)
      if rc != 0:
            sys.exit(rc)

      #  运行内核 执行单元测试
      context = run_kernel(cli_args)
      
      # 解析结果
      analysis_result(
                  utils.extract_result(context)
            )

subcommand_handlers_map = {
	'run': run_handler,
}

def add_run_opts(parser: argparse.ArgumentParser) -> None:
      parser.add_argument(
        "-f", "--file", required=True, help="file"
      )
      parser.add_argument(
        "-d", "--kdir", required=True, help="kdir"
      )
      parser.add_argument(
        "-a", "--arch", required=True, help="arch"
      )

      parser.add_argument(
        "-t", "--timeout",default=300, help="timeout"
      )

pseudo_bool_flag_defaults = {
}
def massage_argv(argv: Sequence[str]) -> Sequence[str]:
	def massage_arg(arg: str) -> str:
		if arg not in pseudo_bool_flag_defaults:
			return arg
		return  f'{arg}={pseudo_bool_flag_defaults[arg]}'
	return list(map(massage_arg, argv))


def main(argv: Sequence[str]):
      parser = argparse.ArgumentParser(
			description='Helps writing and running KUnit tests.')
      subparser = parser.add_subparsers(dest='subcommand')
      run_parser = subparser.add_parser('run', help='Runs KUnit tests.')
      add_run_opts(run_parser)
      cli_args = parser.parse_args(massage_argv(argv))
      subcomand_handler = subcommand_handlers_map.get(cli_args.subcommand, None)
      subcomand_handler(cli_args)


if __name__ == "__main__":
    main(sys.argv[1:])
