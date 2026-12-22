import asyncio
from contextlib import asynccontextmanager

from aiohttp import web

host = 'localhost'

async def handle_results(request):
    print(await request.read())
    return web.Response()

@asynccontextmanager
async def start_webserver(port):
    app = web.Application()
    app.router.add_static('/tests/', path='./tests/')
    app.router.add_static('/harness/', path='./harness/')
    app.router.add_route('POST', '/results', handle_results)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()

    yield f'{host}:{port}'

    await runner.cleanup()
