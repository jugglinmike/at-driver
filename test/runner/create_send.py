import asyncio
import json
import logging

async def find_response(websocket, message_id):
    while True:
        response = json.loads(await websocket.recv())
        if response['id'] == message_id:
            return response

def create_send(protocol_name, websocket):
    logger = logging.getLogger(protocol_name)
    counter = 0

    async def send(method, params):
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
        response = await task
        logger.info(f'Response: {response}')

        if response.get('type') == 'error':
            raise Exception(response['error'])

        return response['result']

    return send
