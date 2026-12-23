from collections.abc import Callable, AsyncIterator, Awaitable
from contextlib import asynccontextmanager
import functools
import json
import logging
from typing import Any
import uuid
import websockets.exceptions

from websockets.asyncio.client import connect, ClientConnection
from websockets.asyncio.server import serve

logger = logging.getLogger('AT Driver server')

async def handle_message(
    webdriver_socket: ClientConnection,
    client_websocket: ClientConnection,
    raw_message: str
) -> None:
    id = None

    try:
        message = json.loads(raw_message)
        id = message.get('id')
        method = message['method']
        params = message['params']
    except Exception as e:
        response = {
          'id': id,
          'error': 'invalid argument',
          'message': ''
        }
        await client_websocket.send(json.dumps(response))
        return

    command = COMMANDS.get(method)
    if not command:
        response = {
          'id': id,
          'error': 'unknown command',
          'message': ''
        }
        await client_websocket.send(json.dumps(response))
        return

    await client_websocket.send(json.dumps({
        'id': id,
        'result': await command(webdriver_socket, params),
    }))

async def handle_connection(
    webdriver_socket: ClientConnection,
    client_websocket: ClientConnection
) -> None:
    while True:
        try:
            raw_message = await client_websocket.recv(decode=True)
            await handle_message(
                webdriver_socket,
                client_websocket,
                raw_message
            )
        # > When the connection is closed, recv() raises ConnectionClosed.
        # > Specifically, it raises ConnectionClosedOK after a normal closure and
        # > ConnectionClosedError after a protocol error or a network failure. This
        # > is how you detect the end of the message stream.
        #
        # https://websockets.readthedocs.io/en/stable/reference/sync/server.html
        except websockets.exceptions.ConnectionClosedOK:
            break

CommandFn = Callable[
    [ClientConnection, dict[str, Any]],
    Awaitable[dict[str, Any]]
]

COMMANDS: dict[str, CommandFn] = dict()

def command(name: str) -> Callable[[CommandFn], CommandFn]:
    def temp(func: CommandFn) -> CommandFn:
        COMMANDS[name] = func
        return func
    return temp

@command('session.new')
async def session_new(
    webdriver_socket: ClientConnection,
    params: dict[str, Any]
) -> dict[str, Any]:
    return {
      'sessionId': str(uuid.uuid4()),
      'capabilities': {}
    }

@command('interaction.pressKeys')
async def interaction_presskeys(
    webdriver_socket: ClientConnection,
    params: dict[str, Any]
) -> dict[str, Any]:
    # TODO: plum in the browsing context ID and then use an action
    return {'foo': 'bar'}

@asynccontextmanager
async def start_atdriver(
    host: str,
    webdriver_socket: ClientConnection
) -> AsyncIterator[ClientConnection]:
    '''A reference implementatoin of an AT Driver server. Rather than defining
    an authentic standalone assistive technology, this implementation observes
    on the conformance test environment directly and simulates AT behavior
    using this priviledged information.'''
    handle = functools.partial(handle_connection, webdriver_socket)

    async with serve(handle, 'localhost', 0) as server:
        name = None

        for socket in server.sockets:
            name = socket.getsockname()
            if len(name) == 2:
                uri = f'ws://{name[0]}:{name[1]}'
                break
        else:
            raise Exception('Could not infer the AT Driver server address')

        logger.info(f'Now listening at {uri}...')

        async with connect(uri) as websocket:
            yield websocket

        logger.info('Closing...')
        server.close()
