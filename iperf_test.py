import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab7.parser import parser


class TestSuite:
    @pytest.mark.parametrize('client', ['baseline', 'slow', 'closed'], indirect=True)
    def test_iperf3_client_connection(self, client):
        output, error = client
        assert not error.strip(), error
        rows = parser(output)
        assert len(rows) >= 10, 'Not enough intervals'
        for row in rows:
            print(row)
            assert row['Transfer'] > 2, 'Transfer too low: {}'.format(row['Transfer'])
            assert row['Bitrate'] > 20, 'Bitrate too low: {}'.format(row['Bitrate'])
