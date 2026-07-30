# ICS2017 Docker 环境

这个仓库可以直接挂载进 Docker 容器运行，不需要把源码复制进镜像。默认配置使用 `linux/amd64` 的 Ubuntu 16.04，并安装 32 位 multilib；这最接近原 PA 要求，也能避免新版本 gcc 因 `-Werror` 报出额外警告。镜像内 apt 使用清华 TUNA 的 Xenial 源，和原 UTM 虚拟机环境保持一致。

## 1. 构建镜像

```bash
docker compose build
```

第一次构建会下载 Ubuntu 和依赖，后面会复用缓存。

## 2. 进入容器

```bash
docker compose run --rm ics
```

进入后目录就是 `/workspace`，并且已经设置好：

```bash
AM_HOME=/workspace/nexus-am
NEMU_HOME=/workspace/nemu
NAVY_HOME=/workspace/navy-apps
```

## 3. 常用命令

编译 NEMU：

```bash
make -C nemu
```

运行 NEMU：

```bash
make -C nemu run
```

编译 AM hello 到 x86-nemu：

```bash
make -C nexus-am/apps/hello ARCH=x86-nemu
```

运行 AM hello：

```bash
make -C nexus-am/apps/hello ARCH=x86-nemu run
```

构建 nanos-lite 前先更新 ramdisk：

```bash
make -C nanos-lite ARCH=x86-nemu update
make -C nanos-lite ARCH=x86-nemu
```

## 图形窗口

默认 `docker-compose.yml` 设置了 `SDL_VIDEODRIVER=dummy`，适合编译和无窗口运行。如果要显示 SDL 窗口，需要在 macOS 上配置 XQuartz，然后这样进入：

```bash
SDL_VIDEODRIVER=x11 DISPLAY=host.docker.internal:0 docker compose run --rm ics
```

如果只是为了跑 PA、测输出和提升速度，保持默认 dummy 模式更省心。
