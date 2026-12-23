import asyncio
import json
import logging
from typing import Any, Awaitable, Callable

from websockets.asyncio.client import ClientConnection

async def find_response(
    websocket: ClientConnection,
    message_id: int
) -> dict[str, Any]:
    while True:
        response: dict[str, Any] = json.loads(await websocket.recv())
        if response['id'] == message_id:
            return response

SendFn = Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]]

def create_send(protocol_name: str, websocket: ClientConnection) -> SendFn:
    '''Create a function that sends a "command" (as defined by WebDriver BiDi
    and AT Driver) on a given WebSocket and waits for the corresponding
    result'''
    logger = logging.getLogger(protocol_name)
    counter = 0

    async def send(method: str, params: dict[str, Any]) -> dict[str, Any]:
        nonlocal counter
        message_id = counter
        counter += 1
        message = {
            'id': message_id,
            'method': method,
            'params': params,
        }
        task = asyncio.create_task(find_response(websocket, message_id))
        logger.info(f'Sending "{method}"...')
        await websocket.send(json.dumps(message))
        response: dict[str, Any] = await task
        logger.info(f'Response: {response}')

        if response.get('type') == 'error':
            raise Exception(response['error'])

        result: dict[str, Any] = response['result']

        return result

    return send
