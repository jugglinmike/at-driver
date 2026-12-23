import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import functools
import json
from typing import Any, Awaitable, Callable

from aiohttp import web

host = 'localhost'

OnResults = Callable[[list[dict[str, Any]]], Awaitable[None]]

async def handle_results(
    on_results: OnResults,
    request: web.Request
) -> web.Response:
    try:
        results = json.loads(await request.read())
        await on_results(results)
    except Exception as e:
        await on_results([{
          'status': 'ERROR',
          'message': f'Unable to parse result: "{str(e)}"',
        }])

    return web.Response()

@asynccontextmanager
async def start_webserver(port: int, on_results: OnResults) -> AsyncIterator[str]:
    '''Start a web server that is capable of serving the test files (including
    their dependencies) and of receiving results as reported from the tests'''
    app = web.Application()
    app.router.add_static('/tests/', path='./tests/')
    app.router.add_static('/harness/', path='./harness/')
    handle = functools.partial(handle_results, on_results)
    app.router.add_route('POST', '/results', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()

    yield f'{host}:{port}'

    await runner.cleanup()
