import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab7.parser import parser

SERVER_IP = '192.168.0.120'
PORT = 5201


def client(server_ip=SERVER_IP, port=PORT, speed=None, udp=False):
    command = ['iperf3', '-c', server_ip, '-p', str(port), '-t', '10', '-i', '1']
    if udp:
        command.append('-u')
    if speed:
        command.extend(['-b', speed])
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
    except OSError as exc:
        return '', str(exc)
    try:
        output, error = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()
        output, error = process.communicate()
        return output, error + '\nExecution timed out'
    if process.returncode and not error.strip():
        error = 'iperf3 exit code: ' + str(process.returncode)
    return output, error


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--speed')
    args.add_argument('--udp', action='store_true')
    args.add_argument('--port', type=int, default=PORT)
    options = args.parse_args()
    output, error = client(SERVER_IP, options.port, options.speed, options.udp)
    print(output)
    if error.strip():
        print('FAIL:', error)
        raise SystemExit(1)
    if options.udp:
        raise SystemExit(0)
    rows = parser(output)
    good = []
    for row in rows:
        print(row)
        if row['Transfer'] > 2 and row['Bitrate'] > 20:
            good.append(row)
    passed = len(rows) >= 10 and len(good) == len(rows)
    print('Intervals meeting criteria: {}/{}'.format(len(good), len(rows)))
    print('PASS' if passed else 'FAIL')
    raise SystemExit(0 if passed else 1)
