# ArmSoM Overlay

简体中文 | [English](README.en.md)

ArmSoM Debian 12 的设备树 Overlay 配置工具。在终端菜单里选择板上的外设配置，保存后重启生效。命令入口用 Bash 编写，Python 负责菜单、设备树元数据校验和启动配置写入。

## 在板上配置外设

**固件已预装工具时，直接运行这一条命令即可。**

```sh
sudo armsom-overlay
```

按空格勾选或取消外设。选 **Save** 保存并继续编辑，或按 **Esc** 核对改动，再选 **OK** 保存并退出。选 **Back** 可以返回编辑。重启板子后，已保存的配置生效。

只想查看时，用 `armsom-overlay --list` 列出各项的启用状态，用 `armsom-overlay --check` 校验当前已启用的配置。也可以用 `--boot-dir DIR` 指定要检查的启动目录。

## 在板上从源码构建并安装

如果固件尚未预装工具，在 **Debian 12 板子的终端**执行以下命令，获取源码、安装工具并打开配置菜单。

```sh
sudo apt install git make python3 device-tree-compiler util-linux
git clone https://github.com/ArmSoM/armsom-overlay.git
cd armsom-overlay
make
sudo make install
sudo armsom-overlay
```

工具由 Bash 和 Python 脚本组成。`make` 检查脚本语法，`sudo make install` 将命令安装到 `/usr/sbin/armsom-overlay`，将 Python 模块安装到 `/usr/lib/armsom-overlay/`。

## 为 SDK 制作预装包（维护者）

需要让新固件预装新版工具时，在 Debian 12 开发机或板子上进入本仓库根目录，直接执行以下命令。

```sh
sudo apt install build-essential dpkg-dev debhelper python3 device-tree-compiler
make deb
```

将生成的 `dist/armsom-overlay_<版本>_arm64.deb` 放入 SDK 的 `debian12/packages/arm64/armsom/`，替换该目录下上一版 `armsom-overlay` 包。SDK 在制作 Debian 12 镜像时会自动安装它。文件名沿用 SDK 的 arm64 目录命名，包内架构为 `all`，armhf 镜像也可复用。

开发时可单独执行 `make test`，或用 `make DESTDIR=/tmp/armsom-overlay-stage install` 检查安装布局。

## 对接板型

工具跟随 `/boot/uEnv/uEnv.txt` 指向的板级模板。菜单条目来自 `#overlay_start` 和 `#overlay_end` 之间的 `dtoverlay=` 行。以 `#dtoverlay=` 开头表示默认关闭。DTBO 可通过 `/metadata` 提供标题、说明、板型兼容性和独占资源。

给已有板增加外设时，在内核中编写 Overlay DTS，把目标加入 DTBO 构建清单，并在板级 uEnv 模板中加入条目。制作全新板型时，还需确认基础 DTB、首启板型识别、内核包更新时的模板选择，以及启动镜像实际包含的文件。沿用上述格式的板型共用同一个工具包。
