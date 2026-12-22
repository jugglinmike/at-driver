from contextlib import asynccontextmanager
import functools
import json
import uuid
import websockets.exceptions

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve

async def atdriver_handle(webdriver_socket, client_websocket):
    try:
        raw_message = await client_websocket.recv()
    # > When the connection is closed, recv() raises ConnectionClosed.
    # > Specifically, it raises ConnectionClosedOK after a normal closure and
    # > ConnectionClosedError after a protocol error or a network failure. This
    # > is how you detect the end of the message stream.
    #
    # https://websockets.readthedocs.io/en/stable/reference/sync/server.html
    except websockets.exceptions.ConnectionClosedOK:
        return

    id = None

    try:
        message = json.loads(raw_message)
        id = message['id']
        method = message['method']
    except:
        response = {
          'id': id,
          'error': 'invalid argument',
          'message': ''
        }
        await client_websocket.send(json.dumps(response))
        return

    if method != 'session.new':
        response = {
          'id': id,
          'error': 'unknown command',
          'message': ''
        }
        await client_websocket.send(json.dumps(response))
        return

    await client_websocket.send(json.dumps({
        'id': id,
        'result': {
          'sessionId': str(uuid.uuid4()),
          'capabilities': {}
        }
    }))

@asynccontextmanager
async def start_atdriver(host, webdriver_socket):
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

        (f'AT Driver now listening at {uri}...')

        async with connect(uri) as websocket:
            yield websocket

        server.close()
