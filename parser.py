import re

ROW = re.compile(
    r'^\[\s*\d+\]\s+(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\s+sec\s+'
    r'(\d+(?:\.\d+)?)\s+([KMGT]?Bytes)\s+'
    r'(\d+(?:\.\d+)?)\s+([KMGT]?bits/sec)'
    r'(?:\s+(\d+)\s+(\d+(?:\.\d+)?)\s+([KMGT]?Bytes))?\s*$'
)


def scale(number, unit, target, base):
    prefixes = ['', 'K', 'M', 'G', 'T']
    prefix = unit[0] if unit[0] in 'KMGT' else ''
    return float(number) * base ** (prefixes.index(prefix) - target)


def parser(output):
    results = []
    for line in output.splitlines():
        match = ROW.fullmatch(line.strip())
        if match is None:
            continue
        start, end, amount, unit, speed, speed_unit, retr, cwnd, cwnd_unit = match.groups()
        if not 0.95 <= round(float(end) - float(start), 2) <= 1.05:
            continue
        results.append({
            'Interval': start + '-' + end,
            'Transfer': scale(amount, unit, 2, 1024),
            'Bitrate': scale(speed, speed_unit, 2, 1000),
            'Retr': int(retr) if retr is not None else None,
            'Cwnd': scale(cwnd, cwnd_unit, 1, 1024) if cwnd is not None else None
        })
    return results
