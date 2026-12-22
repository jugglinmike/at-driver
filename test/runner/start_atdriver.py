from contextlib import asynccontextmanager

import atdriver_reference_implementation

@asynccontextmanager
async def start_atdriver(host, webdriver_socket):
    '''Reference implementation'''
    if host != 'reference-implementation':
        raise NotImplementedError('Only reference implementation is supported.')

    async with atdriver_reference_implementation.start_atdriver(host, webdriver_socket) as atdriver_websocket:
        yield atdriver_websocket
