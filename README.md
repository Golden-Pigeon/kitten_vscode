# kitten_vscode

[中文](./README.md) | [English](./README.en.md)

这个 kitten 做的事情很直接：你用 Kitty 连上远端后，在远端目录里敲一次 `code .`，本地 VS Code 就会用 Remote SSH 打开那个目录。

本地目前支持 macOS 和 Linux。远端不用额外装一堆东西，能正常 SSH 登录，并且有 `python3`、`base64` 和普通 shell 就够了。

## 准备

本地需要：

- Kitty
- VS Code
- 可执行的 `code` 命令；如果不在 `PATH` 里，也可以手动指定
- Python 3

远端需要：

- `sshd`
- `python3`
- `base64`

## 安装

1. 在 `~/.config/kitty/kitty.conf` 里打开 remote control：

```conf
allow_remote_control yes
listen_on unix:${HOME}/.cache/mykitty.sock
```

`mykitty.sock` 只是示例名，换成别的也可以，比如：

```conf
listen_on unix:${HOME}/.cache/kitty-vscode.sock
```

如果这个 kitten 是从 Kitty 里启动的，脚本会优先读 `KITTY_LISTEN_ON`，所以大多数情况下改了 socket 名字也不用改代码。只有在你希望脚本的回退路径和报错提示也一起变时，才需要改 `vssh.py` 里的 `DEFAULT_SOCKET_PATH`。

2. 安装到 Kitty 配置目录：

```bash
make install
```

这一步会把 `vssh.py` 复制到 `~/.config/kitty/vssh.py`。`make install` 和 `make uninstall` 都依赖 `HOME` 来定位这个路径；如果你是在 CI、`env -i` 之类的精简环境里运行，先确认 `HOME` 不是空的。

3. 完全退出 Kitty，再打开一次。不这么做的话，`listen_on` 往往不会生效。

### Linux 客户端

脚本会先找 `code` 和 `code-insiders`，还会顺手试几个常见路径，比如 `/usr/bin/code`、`/snap/bin/code` 和 Flatpak 导出路径。

如果你的 VS Code 不在这些地方，直接指定：

```bash
export VSSH_VSCODE_BIN=/usr/bin/code
```

这行最好放进 shell 配置文件。

### macOS 客户端

macOS 下会试这两个常见路径：

```text
/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code
~/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code
```

如果你的 VS Code 装在别处，也用 `VSSH_VSCODE_BIN` 指过去就行。

## 使用

正常情况下，装好之后可以直接这样连：

```bash
kitten vssh.py myserver
```

如果 Kitty 没有正确找到 `~/.config/kitty/vssh.py`，或者这个简写命令行为不对，就回退到完整写法：

```bash
kitty +kitten ~/.config/kitty/vssh.py myserver
```

SSH 目标更建议写成 `~/.ssh/config` 里已经配好的主机别名，比如 `dev-box`、`prod-app`。端口、用户名、密钥路径都交给 SSH 配置去管，命令会短很多，VS Code Remote SSH 用起来也更顺手。

需要透传 SSH 参数时，也可以这样：

```bash
kitty +kitten ~/.config/kitty/vssh.py -p 2222 user@myserver
kitty +kitten ~/.config/kitty/vssh.py -i ~/.ssh/id_ed25519 my-alias
```

连上之后，Kitty 会把本地 socket 反向转发到远端，并临时放一个叫 `code` 的脚本到远端 `PATH` 里。你在远端任何目录执行 `code .`，本地 VS Code 就会按对应的 Remote SSH URI 打开那个目录。

最常见的用法就是这三步：

1. `kitten vssh.py dev-box`
2. 在远端 `cd /path/to/project`
3. 执行 `code .`

## 排障

### `Kitty Socket not found`

这个报错一般说明 Kitty 没把 remote control socket 挂出来。先看这几件事：

- `~/.config/kitty/kitty.conf` 里有没有 `allow_remote_control yes`
- `listen_on` 指向的是不是你现在实际在用的 socket 路径
- 改完配置后有没有完全退出再重开 Kitty

如果你把 socket 名字从 `mykitty.sock` 改成了别的，先确认 Kitty 确实已经用新路径启动。只有在你还想让脚本的回退路径也跟着改时，才需要动 `vssh.py` 里的 `DEFAULT_SOCKET_PATH`。

### `VS Code CLI not found on local client`

这说明本地没找到 VS Code 启动器。先跑一下：

```bash
which code
```

如果没有输出，就手动指定：

```bash
export VSSH_VSCODE_BIN=/absolute/path/to/code
```

Linux 上常见是 `/usr/bin/code`，macOS 上常见是 `/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code`。

### 远端执行 `code .` 没反应

这类问题最常见的原因就几个：

- 这次 SSH 会话不是通过 `kitten vssh.py ...` 或完整 kitten 命令进来的
- 远端没有 `python3`
- 本地 Kitty 已经退出，或者 socket 已经失效

可以先在远端看一下这两个变量：

```bash
echo "$KITTY_SSH_ALIAS"
echo "$KITTY_REMOTE_SOCKET"
```

正常情况下，这两个都应该有值。

### SSH 能连上，但主机名识别不对

脚本会把第一个非选项参数当成目标主机，所以命令最好尽量贴近标准 `ssh` 的写法，例如：

```bash
kitty +kitten ~/.config/kitty/vssh.py user@host
kitty +kitten ~/.config/kitty/vssh.py -p 2222 user@host
```

如果你的 SSH 参数已经比较复杂，通常直接改用 `~/.ssh/config` 里的主机别名会省事得多。

### `HOME is empty; set HOME before running make install or make uninstall`

这是 Makefile 故意拦下来的，目的是避免 `HOME` 为空时把路径错展开成 `/.config/kitty/vssh.py`。先检查：

```bash
echo "$HOME"
```

如果为空，先把它设对，再执行安装或卸载：

```bash
export HOME=/your/home/path
make install
```

## 卸载

```bash
make uninstall
```
