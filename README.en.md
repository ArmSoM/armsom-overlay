# ArmSoM Overlay

[简体中文](README.md) | English

ArmSoM Overlay lets you configure peripherals on ArmSoM boards running Debian 12. Select device tree overlays in the terminal menu, save your changes and reboot to apply them. The Bash command starts a Python tool that displays the menu, checks overlay metadata and updates the boot configuration.

## Usage

If your firmware includes the tool, open the menu on the board with this command.

```sh
sudo armsom-overlay
```

Press **Space** to enable or disable a peripheral. Choose **Save** to save and keep editing. To finish, press **Esc** to review your changes, then choose **OK** to save and exit or **Back** to keep editing. Reboot the board to apply the saved configuration.

Run `armsom-overlay --list` to see which overlays are enabled or `armsom-overlay --check` to validate the enabled selections. Both commands are read-only. Use `--boot-dir DIR` to inspect a different boot directory.

## Install from source on the board

If you need to install the tool, run these commands on your Debian 12 board.

```sh
sudo apt install git make python3 device-tree-compiler util-linux
git clone https://github.com/ArmSoM/armsom-overlay.git
cd armsom-overlay
make
sudo make install
sudo armsom-overlay
```

`make` checks the Bash and Python syntax. `sudo make install` installs the command at `/usr/sbin/armsom-overlay` and the Python module under `/usr/lib/armsom-overlay/`. Before installing, you can run `./usr/sbin/armsom-overlay --list` from the repository root to see the overlays configured for your board.

## Build a package for the SDK (maintainers)

To include an updated tool in new firmware, run these commands from the repository root on a Debian 12 development machine or board.

```sh
sudo apt install build-essential dpkg-dev debhelper python3 device-tree-compiler
make deb
```

Copy `dist/armsom-overlay_<version>_arm64.deb` into the SDK's `debian12/packages/arm64/armsom/` directory, replacing the previous `armsom-overlay` package. The SDK installs it when building a Debian 12 image. The filename follows the SDK's arm64 directory convention. The package declares `Architecture: all`, so armhf images can use it too.

Run `make test` to run the tests, or `make DESTDIR=/tmp/armsom-overlay-stage install` to inspect the installation layout.

## Add support for a board or peripheral

The tool reads the board template selected by `/boot/uEnv/uEnv.txt`. Each `dtoverlay=` line between `#overlay_start` and `#overlay_end` supplies a menu entry. A line beginning with `#dtoverlay=` marks a disabled overlay. A DTBO can use its `/metadata` node to declare a title, description, compatible boards and exclusive resources.

To add a peripheral to an existing board, write the overlay DTS in the kernel tree, add its DTBO target to the build list and add a matching entry to the board's uEnv template. For a new board, also verify the base DTB, board identification at first boot, template selection during kernel package updates and the files included in the boot image. Boards that use this layout can share the same tool package.
