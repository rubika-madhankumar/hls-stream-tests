# HLS Stream Tests
Generates a 10 second HLS stream with FFmpeg, serves it over HTTP and checks it with pytest and requests.

## Run (needs Python and FFmpeg)
    pip install -r requirements.txt
    pytest -v
    python make_stream.py   # creates ./stream to inspect or demo

## Docker
    docker build -t hls-tests .
    docker run --rm hls-tests
