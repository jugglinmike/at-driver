from contextlib import asynccontextmanager
import re
import shutil
import subprocess
import tempfile

from websockets.asyncio.client import connect

@asynccontextmanager
async def start_webdriver():
    firefox = shutil.which('firefox')
    profile_directory = tempfile.mkdtemp(prefix='at-driver-')
    process = subprocess.Popen(
        [firefox, '--remote-debugging-port', '0', '--profile', profile_directory],
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        match = re.search(r'\bwss?://[^\s]+', process.stderr.readline())
        if not match:
            raise Exception('Could not infer WebSocket server host name')
        async with connect(f'{match[0]}/session') as websocket:
            yield websocket
    finally:
        process.kill()
        shutil.rmtree(profile_directory)
