# kitten_vscode

[中文](./README.md) | [English](./README.en.md)

This kitten is simple on purpose: connect to a remote host from Kitty, run `code .` in that remote directory, and local VS Code opens the same folder through Remote SSH.

The local client currently supports macOS and Linux. The remote side does not need much beyond a normal SSH setup, `python3`, `base64`, and a standard shell.

## Requirements

Local machine:

- Kitty
- VS Code
- A working `code` command, or a manually configured path to the VS Code launcher
- Python 3

Remote machine:

- `sshd`
- `python3`
- `base64`

## Installation

1. Enable remote control in `~/.config/kitty/kitty.conf`:

```conf
allow_remote_control yes
listen_on unix:${HOME}/.cache/mykitty.sock
```

`mykitty.sock` is only an example name. You can change it to something else, for example:

```conf
listen_on unix:${HOME}/.cache/kitty-vscode.sock
```

When this kitten is launched from Kitty, the script checks `KITTY_LISTEN_ON` first, so changing the socket name usually does not require a code change. Only update `DEFAULT_SOCKET_PATH` in `vssh.py` if you also want the fallback path and error messages to match.

2. Install the kitten into Kitty's config directory:

```bash
make install
```

This copies `vssh.py` to `~/.config/kitty/vssh.py`. Both `make install` and `make uninstall` depend on `HOME` to resolve that path, so if you are running inside CI, `env -i`, or another stripped environment, make sure `HOME` is set.

3. Fully quit Kitty and start it again. If you skip this, `listen_on` often will not take effect.

### Linux client

The script first looks for `code` and `code-insiders`, then tries a few common locations such as `/usr/bin/code`, `/snap/bin/code`, and Flatpak export paths.

If your VS Code launcher lives somewhere else, set it directly:

```bash
export VSSH_VSCODE_BIN=/usr/bin/code
```

It is usually easiest to put that in your shell startup file.

### macOS client

On macOS, the script checks these common paths:

```text
/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code
~/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code
```

If VS Code is installed elsewhere, point `VSSH_VSCODE_BIN` to it.

## Usage

In the normal case, once installation is done, this short form should work:

```bash
kitten vssh.py myserver
```

If Kitty does not find `~/.config/kitty/vssh.py`, or the short form behaves oddly, fall back to the full command:

```bash
kitty +kitten ~/.config/kitty/vssh.py myserver
```

It is better to use a host alias from `~/.ssh/config`, such as `dev-box` or `prod-app`, instead of spelling out user, port, and key settings on every command. That also fits VS Code Remote SSH better.

If you need to pass standard SSH options, that works too:

```bash
kitty +kitten ~/.config/kitty/vssh.py -p 2222 user@myserver
kitty +kitten ~/.config/kitty/vssh.py -i ~/.ssh/id_ed25519 my-alias
```

After the connection is up, Kitty reverse-forwards the local socket to the remote machine and temporarily injects a `code` script into the remote `PATH`. Running `code .` in any remote directory makes local VS Code open that folder through the matching Remote SSH URI.

The common workflow is:

1. `kitten vssh.py dev-box`
2. On the remote host, `cd /path/to/project`
3. Run `code .`

## Troubleshooting

### `Kitty Socket not found`

This usually means Kitty did not expose the remote control socket. Check these first:

- `~/.config/kitty/kitty.conf` contains `allow_remote_control yes`
- `listen_on` points to the socket path you actually use
- you fully quit and restarted Kitty after editing the config

If you renamed the socket from `mykitty.sock` to something else, first make sure Kitty is really running with the new path. Only change `DEFAULT_SOCKET_PATH` in `vssh.py` if you also want the script's fallback behavior to use that new path.

### `VS Code CLI not found on local client`

This means the local client could not find the VS Code launcher. Start with:

```bash
which code
```

If that prints nothing, set the launcher path yourself:

```bash
export VSSH_VSCODE_BIN=/absolute/path/to/code
```

On Linux this is often `/usr/bin/code`. On macOS it is often `/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code`.

### `code .` does nothing on the remote side

The common causes are pretty mundane:

- this SSH session was not started through `kitten vssh.py ...` or the full kitten command
- the remote machine does not have `python3`
- local Kitty has exited, or the socket is no longer valid

Check these two variables on the remote host:

```bash
echo "$KITTY_SSH_ALIAS"
echo "$KITTY_REMOTE_SOCKET"
```

Both should have values in a healthy session.

### SSH connects, but the host name is parsed incorrectly

The script treats the first non-option argument as the target host, so it is safest to keep the command close to normal `ssh` usage, for example:

```bash
kitty +kitten ~/.config/kitty/vssh.py user@host
kitty +kitten ~/.config/kitty/vssh.py -p 2222 user@host
```

If your SSH command line is getting complicated, switching to a host alias in `~/.ssh/config` is usually the cleaner fix.

### `HOME is empty; set HOME before running make install or make uninstall`

This is a deliberate Makefile guard. It prevents the install path from accidentally expanding to `/.config/kitty/vssh.py` when `HOME` is empty. Check:

```bash
echo "$HOME"
```

If it is empty, set it first, then run install or uninstall again:

```bash
export HOME=/your/home/path
make install
```

## Uninstall

```bash
make uninstall
```
