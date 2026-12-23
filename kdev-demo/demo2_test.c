#include <kunit/test.h>


static int total = 0;


static int add1(int a, int b)
{

      return a + b;
}
static int add_total1(int a)
{
      total += a;

      return total;
}

static int demo2_test_init(struct kunit *test)
{
      // char *aaa = NULL;
      // *aaa = 'x';
      return 0;
}

int get_user_id(void);
static void demo2_test_01(struct kunit *test)
{

      KUNIT_ASSERT_EQ(test, add1(1, 1), 2);

      KUNIT_ASSERT_EQ(test, add_total1(1), 1);
}

static void get2_user_id_test(struct kunit *test)
{

      KUNIT_ASSERT_EQ(test, get_user_id(), 10086);
}

static void demo2_test_exit(struct kunit *test)
{
}

static struct kunit_case demo2_tests[] = {
    KUNIT_CASE(demo2_test_01),
    KUNIT_CASE(get2_user_id_test),
    {/* sentinel */}};

static struct kunit_suite demo2_test_suite = {
    .name = "demo2",
    .init = demo2_test_init,
    .exit = demo2_test_exit,
    .test_cases = demo2_tests,
};
kunit_test_suite(demo2_test_suite);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Your Name");
MODULE_DESCRIPTION("A simple Hello World driver");
MODULE_VERSION("1.0");