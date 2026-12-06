import time
import sys
from datetime import datetime
from pathlib import Path
from shlex import quote

import paramiko
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab7.client import client as run_iperf, SERVER_IP, PORT

USERNAME = 'rogatkin_io_32'
KEY = Path.home() / '.ssh' / 'lab7_ed25519'
CLOSED_PORT = 123


def listening(ssh, port):
    _, stdout, stderr = ssh.exec_command("ss -H -ltn 'sport = :{}'".format(port), timeout=5)
    data = stdout.read()
    if stdout.channel.recv_exit_status() != 0:
        pytest.fail(stderr.read().decode())
    return bool(data.strip())


@pytest.fixture
def server():
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys(str(Path.home() / '.ssh' / 'known_hosts'))
    try:
        ssh.connect(SERVER_IP, username=USERNAME, key_filename=str(KEY),
                    allow_agent=False, look_for_keys=False, timeout=5, auth_timeout=5)
        print('SSH connected')
        assert not listening(ssh, PORT), 'Stop the manual iperf3 server first'
        assert not listening(ssh, CLOSED_PORT), 'Negative-test port must be free'
        command = 'timeout -k 2s 25s iperf3 -s -1 -B {} -p {}'.format(quote(SERVER_IP), PORT)
        _, stdout, stderr = ssh.exec_command(command)
        try:
            for _ in range(20):
                if listening(ssh, PORT):
                    break
                if stdout.channel.exit_status_ready():
                    pytest.fail(stderr.read().decode() or 'Server exited early')
                time.sleep(0.2)
            else:
                pytest.fail('Server did not start')
            print('Server ready on', PORT)
            yield PORT
        finally:
            stdout.channel.recv_exit_status()
    finally:
        ssh.close()
        print('SSH closed')


@pytest.fixture
def client(server, request):
    scenario = request.param
    speed = '5M' if scenario == 'slow' else None
    port = CLOSED_PORT if scenario == 'closed' else server
    output, error = run_iperf(SERVER_IP, port, speed)
    with Path(__file__).with_name('results.log').open('a', encoding='utf-8') as log:
        log.write('\n=== {} | {} | port {} ===\n'.format(datetime.now().isoformat(timespec='seconds'), scenario, port))
        log.write('STDOUT:\n' + (output.strip() or 'No output') + '\n')
        log.write('STDERR:\n' + (error.strip() or 'No errors') + '\n')
    return output, error
