# ArmSoM Overlay

ArmSoM Debian 12 的设备树 Overlay 配置工具。在终端菜单里选择板上的外设配置，保存后重启生效。命令入口用 Bash 编写，Python 负责菜单、设备树元数据校验和启动配置写入。

## 在板上从源码安装

将本仓库克隆或复制到 Debian 12 板上，进入项目根目录执行以下命令。Bash 和 Python 源码可以直接运行。

```sh
sudo apt install make python3 device-tree-compiler util-linux
make
sudo make install
sudo /usr/sbin/armsom-overlay
```

安装路径是 `/usr/sbin/armsom-overlay` 和 `/usr/lib/armsom-overlay/overlay.py`。安装和更新工具都不会修改当前板型的配置或开启摄像头。也可以先从源码目录运行 `./usr/sbin/armsom-overlay --list` 查看菜单条目。

## 使用

```sh
armsom-overlay --list
armsom-overlay --check
sudo armsom-overlay
```

在菜单里按空格切换选项，选择 **Save** 保存并继续编辑，按 **Esc** 查看改动并退出。运行 `--list` 和 `--check` 只读取配置。使用 `--boot-dir DIR` 可指定用于验证的启动目录。

## 构建 Debian 包

在 Debian 12 的板子或开发机上，从本仓库根目录执行以下命令。

```sh
sudo apt install build-essential dpkg-dev debhelper python3 device-tree-compiler
make deb
```

生成的 `dist/armsom-overlay_<版本>_arm64.deb` 可在板上使用 APT 安装和升级。文件名沿用 SDK 的 arm64 目录命名，包内架构为 `all`，armhf 镜像也可复用。制作 SDK 镜像时，将该包放入 `debian12/packages/arm64/armsom/`，替换该目录下上一版本的 `armsom-overlay` 包。

```sh
version=$(dpkg-parsechangelog -S Version)
sudo apt install "./dist/armsom-overlay_${version}_arm64.deb"
```

开发时可单独执行 `make test`，或用 `make DESTDIR=/tmp/armsom-overlay-stage install` 检查安装布局。

## 对接板型

工具跟随 `/boot/uEnv/uEnv.txt` 指向的板级模板。菜单条目来自 `#overlay_start` 和 `#overlay_end` 之间的 `dtoverlay=` 行。以 `#dtoverlay=` 开头表示默认关闭。DTBO 可通过 `/metadata` 提供标题、说明、板型兼容性和独占资源。

给已有板增加外设时，在内核中编写 Overlay DTS，把目标加入 DTBO 构建清单，并在板级 uEnv 模板中加入条目。制作全新板型时，还需确认基础 DTB、首启板型识别、内核包更新时的模板选择，以及启动镜像实际包含的文件。沿用上述格式的板型共用同一个工具包。
