import functools
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from make_stream import make_stream


@pytest.fixture(scope="module")
def base_url(tmp_path_factory):
    folder = make_stream(tmp_path_factory.mktemp("stream"))
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(folder))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="module")
def playlist(base_url):
    response = requests.get(f"{base_url}/index.m3u8", timeout=5)
    assert response.status_code == 200
    return response.text.splitlines()


def segments(lines):
    return [line for line in lines if line.endswith(".ts")]


def test_playlist_header_and_end(playlist):
    assert playlist[0] == "#EXTM3U"
    assert playlist[-1] == "#EXT-X-ENDLIST"


def test_total_duration(playlist):
    total = sum(float(l.split(":")[1].rstrip(",")) for l in playlist if l.startswith("#EXTINF"))
    assert total == pytest.approx(10, abs=0.5)


def test_all_segments_downloadable(base_url, playlist):
    names = segments(playlist)
    assert names
    for name in names:
        response = requests.get(f"{base_url}/{name}", timeout=5)
        assert response.status_code == 200
        assert response.content[0] == 0x47  # MPEG-TS sync byte


def test_missing_segment_returns_404(base_url):
    assert requests.get(f"{base_url}/missing.ts", timeout=5).status_code == 404
