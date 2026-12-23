from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import re
import shutil
import subprocess
import tempfile

from websockets.asyncio.client import connect, ClientConnection

@asynccontextmanager
async def start_webdriver() -> AsyncIterator[ClientConnection]:
    '''Launch Firefox and create a WebSocket connection to the WebDriver BiDi
    server it exposes'''

    firefox = shutil.which('firefox')

    if firefox is None:
        raise Exception('Cannot start WebDriver server: firefox executable not found')

    profile_directory = tempfile.mkdtemp(prefix='at-driver-')
    process = subprocess.Popen(
        [firefox, '--remote-debugging-port', '0', '--profile', profile_directory],
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        if process.stderr is None:
            raise Exception('Could not infer WebSocket server host name')

        match = re.search(r'\bwss?://[^\s]+', process.stderr.readline())

        if not match:
            raise Exception('Could not infer WebSocket server host name')
        async with connect(f'{match[0]}/session') as websocket:
            yield websocket
    finally:
        process.kill()
        shutil.rmtree(profile_directory)
