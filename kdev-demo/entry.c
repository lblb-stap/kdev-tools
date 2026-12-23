#include <linux/init.h>
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/syscalls.h>
#include <linux/tracepoint.h>
#include <linux/sched.h> // for current and current->pid

// 定义tracepoint结构体
static struct tracepoint *tp_sys_enter = NULL;

// 定义tracepoint的回调函数
static void syscall_enter_probe(struct pt_regs *regs, long id)
{
    // 获取系统调用号
    // long syscall = syscall_get_nr(current, regs);

    // 检查是否是connect系统调用
    if (id == __NR_connect)
    {
        // 获取当前进程ID
        pid_t pid = current->pid;

        // 打印调试信息
        printk(KERN_INFO "Intercepted connect system call from PID %d\n", pid);

        // 这里可以添加更多的逻辑来处理connect系统调用
    }
}

static void visit_tracepoint(struct tracepoint *tp, void *priv)
{
    if (!strcmp(tp->name, "sys_enter"))
        tp_sys_enter = tp;
}

static int __init hello_init(void)
{

    for_each_kernel_tracepoint(visit_tracepoint, NULL);
    if (tp_sys_enter == NULL)
    {
        printk("tp_sys_enter == NULL \n");
        return -ENOENT;
    }

    int rc = tracepoint_probe_register(tp_sys_enter, syscall_enter_probe, NULL);
    printk("rc: %d \n",rc);

    // compat_register_trace(syscall_enter_probe,
    //                       "sys_enter",
    //                       tp_sys_enter);
    // she
    // 获取sys_enter tracepoint
    // sys_enter_tp = tracepoint_get("syscalls", "sys_enter");
    // if (!sys_enter_tp)
    // {
    //     printk(KERN_ERR "Failed to get sys_enter tracepoint\n");
    //     return -ENODEV;
    // }

    // tracepoint_probe_register(sys_enter_tp, trace_connect, NULL);
    return rc;
}

static void __exit hello_exit(void)
{


    tracepoint_probe_unregister(tp_sys_enter, syscall_enter_probe, NULL);
}

MODULE_LICENSE("GPL");

module_init(hello_init);
module_exit(hello_exit);