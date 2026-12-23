import argparse
import os
from typing import Iterable, Iterator, List, Optional, Tuple, Sequence,Union



def extract_result(kernel_output: Union[str, Iterable[str]]) -> Iterator[str]:
    start_marker = "------------start--------------"
    end_marker = "------------end--------------"
    found_start = False

    # 兼容直接传入完整字符串 (str) 或 按行迭代的流 (如 proc.stdout / list[str])
    lines = kernel_output.splitlines() if isinstance(kernel_output, str) else kernel_output

    for line in lines:
        clean_line = line.rstrip('\r\n')
        if start_marker in clean_line:
            found_start = True
            continue
        if found_start:
            if end_marker in clean_line:
                break
            yield clean_line
            
# def extract_result(kernel_output: Iterable[str]) -> Iterator[str]:
#     # 标记行
#     start_marker = "------------start--------------"
#     end_marker = "------------end--------------"
    
    
#     # 标志变量，用于跟踪是否已经找到开始标记
#     found_start = False
    
#     # 打开文件进行读取
#     # with open(input_filename, 'r', encoding='utf-8') as file:
#         # 逐行读取文件内容
#     for line in kernel_output:
#             # 如果找到了开始标记行
#         print(f"line ${line}")
#         if start_marker in line:
#             print("标志已经找到..")
#             found_start = True
#             continue  # 跳过开始标记行
#             # 如果找到了结束标记行
#         elif end_marker in line:
#             break  # 结束循环，跳过结束标记行
#             # 如果已经找到了开始标记行
#         elif found_start:
#             yield line
    
