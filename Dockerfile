FROM kdev-tools/debian-gcc12


# 拷贝linux内核源码
ADD kernels/linux-6.9.tar.xz /data

# vcpkg
#ADD opt/vcpkg.tar.xz /opt

#拷贝 Kunit 工具包
COPY tools /tools

ENV LINUX_6_9=/data/linux-6.9
ENV TOOLS_DIR=/tools
#ENV VCPKG_ROOT=/opt/vcpkg


WORKDIR /work