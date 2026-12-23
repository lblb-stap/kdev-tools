FROM debian:12


RUN sed -i 's/deb.debian.org/mirrors.ustc.edu.cn/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y \
        automake \
        autoconf \
        bc \
        binutils-dev \
        binutils-multiarch \
        bison \
        clang-format \
        cmake \
        crash \
        curl \
        coreutils \
        cpplint \
        file \
        flex \
        gettext \
        make \
        gcc \
        gcc-multilib \
        g++-multilib \
        gdb \
        git \
        lcov \
        libelf-dev \
        libdw-dev \
        libncurses-dev \
        linux-perf \
        ninja-build \
        nodejs \
        npm \
        pkg-config \
        python3-pip \
        qemu-system \
        qemu-utils \
        tar \
        subversion \
        unzip \
        vim \
        wget

WORKDIR /work
