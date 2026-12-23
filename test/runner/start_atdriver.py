from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from websockets.asyncio.client import ClientConnection

import atdriver_reference_implementation

@asynccontextmanager
async def start_atdriver(
    host: str, webdriver_socket: ClientConnection
) -> AsyncIterator[ClientConnection]:
    '''Create a WebSocket connection to some AT Driver server'''

    if host != 'reference-implementation':
        raise NotImplementedError('Only reference implementation is supported.')

    async with atdriver_reference_implementation.start_atdriver(host, webdriver_socket) as atdriver_websocket:
        yield atdriver_websocket
