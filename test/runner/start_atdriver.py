from contextlib import asynccontextmanager
import functools

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve

from atdriver_reference_implementation import atdriver_handle

@asynccontextmanager
async def start_atdriver(host, webdriver_socket):
    '''Reference implementation'''
    if host != 'reference-implementation':
        raise NotImplementedError('Only reference implementation is supported.')
    handle = functools.partial(atdriver_handle, webdriver_socket)
    async with serve(handle, 'localhost', 0) as server:
        name = None

        for socket in server.sockets:
            name = socket.getsockname()
            if len(name) == 2:
                uri = f'ws://{name[0]}:{name[1]}'
                break
        else:
            raise Exception('Could not infer the AT Driver server address')

        print(f'AT Driver now listening at {uri}...')

        async with connect(uri) as websocket:
            yield websocket

        server.close()
