# 截图说明

截完图把 PNG 放在这个目录下，然后取消 main.tex 里对应 `\includegraphics` 前的注释。

所有命令都在虚拟机上执行，先 SSH 进去：

```bash
ssh aygnep@192.168.64.2
export AM_HOME=~/ics2017/nexus-am
cd ~/ics2017/nemu
```

---

## 1. good-trap.png

先编译全部 cputest，再运行单个测试：

```bash
make -C $AM_HOME/tests/cputest ARCH=x86-nemu
./build/nemu -b $AM_HOME/tests/cputest/build/add-x86-nemu.bin
```

截图要点：包含 `Welcome to NEMU!` 和 `nemu: HIT GOOD TRAP at eip = ...`。

如果想截全部测试通过的图：

```bash
bash runall.sh
```

截图要点：所有测试都显示 `PASS!`。

---

## 2. static-inline-error.png

去掉 rtl_li 的 static 后编译，截取链接报错：

```bash
cp include/cpu/rtl.h /tmp/rtl.h.bak
sed -i 's/static inline void rtl_li/inline void rtl_li/' include/cpu/rtl.h
make clean && make 2>&1
cp /tmp/rtl.h.bak include/cpu/rtl.h
```

截图要点：包含 `multiple definition of 'rtl_li'` 报错信息。

---

## 3. make-n-output.png

用 make -n 查看构建命令（不实际执行）：

```bash
make clean
make -n
```

截图要点：包含 `gcc -O2 -MMD ... -c -o ...` 编译命令和最后的 `gcc -O2 -o build/nemu ... -lSDL2 -lreadline` 链接命令。

---

## 4. benchmark-result.png

运行 dhrystone：

```bash
make -C $AM_HOME/apps/dhrystone ARCH=x86-nemu
./build/nemu -b $AM_HOME/apps/dhrystone/build/dhrystone-x86-nemu.bin
```

备选，运行 coremark：

```bash
make -C $AM_HOME/apps/coremark ARCH=x86-nemu
./build/nemu -b $AM_HOME/apps/coremark/build/coremark-x86-nemu.bin
```

截图要点：benchmark 的输出。如果只有 HIT GOOD TRAP 没有分数，也可以截，caption 里标 TODO 说明。

---

## 截图建议

- 终端全屏，字体调大，确保文字清晰
- 保存为 PNG 格式
