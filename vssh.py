import os
import sys
import base64
import json
import socket
from typing import List, Optional

# ==============================================================================
# [配置区域]
# ==============================================================================
DEFAULT_SOCKET_PATH = "~/.cache/mykitty.sock"

# [macOS 专用路径]
VSCODE_BIN_PATH = '/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code'
# ==============================================================================

def find_target_host(args: List[str]) -> Optional[str]:
    flags_with_args = {
        '-b', '-c', '-D', '-E', '-e', '-F', '-I', '-i', '-J', '-L',
        '-l', '-m', '-O', '-o', '-p', '-Q', '-R', '-S', '-W', '-w'
    }
    i = 0
    while i < len(args):
        arg = args[i]
        if arg.startswith('-'):
            if arg in flags_with_args:
                i += 2
                continue
            else:
                i += 1
                continue
        else:
            return arg
    return None

def get_local_socket_path():
    # 策略 A: 环境变量
    socket_env = os.environ.get('KITTY_LISTEN_ON', '')
    if socket_env.startswith('unix:'):
        path = socket_env.replace('unix:', '', 1)
        if os.path.exists(path):
            return path
    
    # 策略 B: 默认路径 + PID
    base_path = os.path.expanduser(DEFAULT_SOCKET_PATH)
    path_with_pid = f"{base_path}-{os.getppid()}"
    if os.path.exists(path_with_pid):
        return path_with_pid

    # 策略 C: 默认路径
    if os.path.exists(base_path):
        return base_path
        
    return None

# --- 远程脚本 ---
REMOTE_SCRIPT_RAW = r"""#!/bin/sh
if [ -z "$KITTY_SSH_ALIAS" ]; then
    echo "Error: KITTY_SSH_ALIAS is not set."
    exit 1
fi
CURRENT_DIR=$(pwd)
URI="vscode-remote://ssh-remote+${KITTY_SSH_ALIAS}${CURRENT_DIR}"
echo "Opening VS Code at: $CURRENT_DIR"

python3 -c "
import sys, socket, json, os

socket_path = os.environ.get('KITTY_REMOTE_SOCKET')
uri = sys.argv[1]
vscode_path = 'VSCODE_PATH_PLACEHOLDER'

payload = {
    'cmd': 'launch',
    'version': [0, 14, 2],
    'no_response': True,
    'payload': {
        'type': 'background',
        'args': [vscode_path, '--folder-uri', uri]
    }
}

try:
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.connect(socket_path)
    
    # [核心修正]
    # 必须按照 DCS (Device Control String) 格式包装 JSON
    # 格式: <ESC>P@<JSON><ESC>\
    # \x1b 是 ESC 的十六进制
    
    json_str = json.dumps(payload)
    # 注意：在 Python 字符串中，反斜杠需要转义，所以结尾是 \\
    msg = f'\x1bP@kitty-cmd{json_str}\x1b\\\\'
    
    s.sendall(msg.encode('utf-8'))
    s.close()
except Exception as e:
    print(f'Error talking to kitty socket: {e}')
" "$URI"
"""

def main(args: list[str]):
    user_args = args[1:]
    if not user_args:
        print("Usage: kitty +kitten vssh.py [options] <hostname>")
        return

    target_host = find_target_host(user_args)
    if not target_host:
        print("Error: Could not determine hostname.")
        return

    local_socket = get_local_socket_path()
    
    if not local_socket:
        config_path = DEFAULT_SOCKET_PATH.replace(os.path.expanduser("~"), "${HOME}")
        print("\n\033[91m[Fatal Error] Kitty Socket not found!\033[0m")
        print(f"Searched for: {os.path.expanduser(DEFAULT_SOCKET_PATH)} (and with PID suffix)")
        print("---------------------------------------------------")
        print("Please ensure your \033[1m~/.config/kitty/kitty.conf\033[0m contains:")
        print("  \033[93mallow_remote_control yes\033[0m")
        print(f"  \033[93mlisten_on unix:{config_path}\033[0m")
        print("\nAnd don't forget to \033[1mFully Quit (Cmd+Q)\033[0m and restart Kitty.")
        return

    remote_socket = f"/tmp/kitty_remote_{os.getpid()}.sock"
    remote_bin_dir = f"/tmp/kitty_vssh_bin_{os.getpid()}"
    remote_script_path = f"{remote_bin_dir}/code"

    final_script_content = REMOTE_SCRIPT_RAW.replace('VSCODE_PATH_PLACEHOLDER', VSCODE_BIN_PATH)

    script_b64 = base64.b64encode(final_script_content.encode('utf-8')).decode('ascii')
    decode_cmd = "(base64 -d 2>/dev/null || base64 -D)"

    remote_command = (
        f"mkdir -p {remote_bin_dir} && "
        f"echo '{script_b64}' | {decode_cmd} > {remote_script_path} && "
        f"chmod +x {remote_script_path} && "
        f"export PATH={remote_bin_dir}:$PATH && "
        f"export KITTY_REMOTE_SOCKET={remote_socket} && "
        f"export KITTY_SSH_ALIAS='{target_host}' && "
        f"exec $SHELL -l"
    )

    print(f"🚀 Connecting to {target_host}...")
    print(f"🔗 Forwarding: {remote_socket} -> {local_socket}")

    proxy_vars = ["http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]
    for var in proxy_vars:
        if var in os.environ:
            del os.environ[var]

    cmd = [
        "ssh", 
        "-R", f"{remote_socket}:{local_socket}",
        *user_args,
        "-t", 
        remote_command
    ]

    sys.stdout.flush()
    os.execvp("ssh", cmd)

if __name__ == '__main__':
    main(sys.argv)