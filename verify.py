"""Check the built CLI without using a model or touching any account."""
import json
import os
from pathlib import Path
import subprocess
import sys

binary, version = sys.argv[1:]
actual = subprocess.check_output([binary, '--version'], text=True).strip()
if actual != 'codex-cli ' + version:
    sys.exit(f'Unexpected CLI version: {actual!r}')
request = {'jsonrpc': '2.0', 'method': 'initialize', 'id': 42,
           'params': {'clientName': 'shell-check'}}
env = os.environ.copy()
env.pop('CODEX_POWERSHELL_PATH', None)
with subprocess.Popen([binary, 'exec-server', '--listen', 'stdio'], env=env,
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as server:
    server.stdin.write(json.dumps(request) + '\n')
    server.stdin.flush()
    try:
        for line in server.stdout:
            reply = json.loads(line)
            if reply.get('id') == 42:
                shell = reply['result']['environmentInfo']['shell']
                break
        else:
            sys.exit('No shell information received')
    finally:
        server.stdin.close()
    if server.wait(timeout=20) != 0:
        sys.exit('Shell detection failed')
expected = Path('C:/Program Files/Git/bin/bash.exe')
if shell['name'] != 'bash' or not Path(shell['path']).samefile(expected):
    sys.exit(f'Unexpected default shell: {shell}')
result = subprocess.check_output([shell['path'], '-lc', 'printf git-bash-ok'], text=True)
if result != 'git-bash-ok':
    sys.exit('Git Bash did not run the test command')
print(f'{actual} selected Git Bash and executed a login shell')
