#include <linux/kernel.h>

int get_user_id(void);
void hello_zhangsan(void);

int get_user_id(void)
{
      return 10086;
}
void hello_zhangsan(void)
{
      printk("hello zhangsan \n");
}