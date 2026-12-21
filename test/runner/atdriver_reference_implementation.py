import json
import uuid

async def atdriver_handle(webdriver_socket, client_websocket):
    raw_message = await client_websocket.recv()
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
