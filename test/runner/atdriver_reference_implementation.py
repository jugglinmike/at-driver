import json
import uuid
import websockets.exceptions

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
