#include <kunit/test.h>


static int total = 0;

static int add(int a, int b)
{
      return a + b;
}
static int add_total(int a)
{
      total += a;

      return total;
}

static int demo_test_init(struct kunit *test)
{
      return 0;
}

int get_user_id(void);
static void demo_test_01(struct kunit *test)
{

      KUNIT_ASSERT_EQ(test, add(1, 1), 2);

      KUNIT_ASSERT_EQ(test, add_total(1), 1);
}

static void get_user_id_test(struct kunit *test)
{

      KUNIT_ASSERT_EQ(test, get_user_id(), 10086);
}

static void demo_test_exit(struct kunit *test)
{
}

static struct kunit_case demo_tests[] = {
    KUNIT_CASE(demo_test_01),
    KUNIT_CASE(get_user_id_test),
    {/* sentinel */}};

static struct kunit_suite demo1_test_suite = {
    .name = "demo",
    .init = demo_test_init,
    .exit = demo_test_exit,
    .test_cases = demo_tests,
};

kunit_test_suite(demo1_test_suite);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Your Name");
MODULE_DESCRIPTION("A simple Hello World driver");
MODULE_VERSION("1.0");