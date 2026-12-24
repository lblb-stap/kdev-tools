CONFIG_MODULE_SIG=n

MAKETYPE ?= release

koname = kdev-demo


unit_koname=$(koname)_unit

ifeq ($(KDIR), )
KDIR:=/lib/modules/$(shell uname -r)/build
endif

# 系统条件判断（必须添加,又py调用）
ifeq ($(MAKETYPE), unit)
	GCOV_PROFILE := y
    $(koname)_unit-objs := demo1_test.o demo2_test.o user.o
    koname := $(unit_koname)
else
	$(koname)-objs := entry.o user.o
endif

obj-m += $(koname).o

all: 
	$(MAKE) -C $(KDIR) M=$(PWD) modules


clean:
	rm -f *.o *.mod.c .*.cmd *.ko *.gcda *.mod *.gcov *.gcno Module.symvers modules.order *.info

# 开发自测用的: make test 即可
test: 
	docker run -it --rm \
		--privileged	\
		--device=/dev/kvm  \
		-v $(PWD):/work \
		kdev-tools/kdev-tools /tools/kunit_tools/kunit.py run -d LINUX_6_9 -f $(unit_koname) -a aarch64

# ci/cd 调用 不需关注
kunit:
	/tools/kunit_tools/kunit.py run -d LINUX_6_9 -f $(unit_koname) -a aarch64



