#!/usr/bin/env python3

import argparse
import asyncio
from contextlib import asynccontextmanager
import logging
import os
import sys
import time
from typing import Any

from create_send import create_send
from start_atdriver import start_atdriver
from start_webdriver import start_webdriver
from start_webserver import start_webserver

class Formatter(argparse.ArgumentDefaultsHelpFormatter, argparse.RawDescriptionHelpFormatter):
    pass

EXAMPLE_USAGE = '''examples:
    run.py --at-driver-host http://localhost:3131 test1.html
    run.py --at-driver-host reference-implementation test1.html test2.html
'''

SubtestResults = list[dict[str, str]]

class ResultsQueue(asyncio.Queue[SubtestResults]):
    collected: list[SubtestResults]

    def __init__(self) -> None:
        super().__init__(1)
        self.collected = []

    async def get(self) -> SubtestResults:
        value = await super().get()
        self.collected.append(value)
        return value

async def main(at_driver_host: str, log_level: str, tests: list[str]) -> int:
    # TODO: implement test-running
    # 1. start webdriver
    # 2. create session
    # 3. for each test:
    #    1. navigate to test
    #    2. collect results
    # 4. close webdriver
    # 5. report results
    logging.basicConfig(level=log_level)
    results_queue = ResultsQueue()

    async with start_webserver(8000, results_queue.put) as webserver_url:
        async with start_webdriver() as webdriver_websocket:
            async with start_atdriver(at_driver_host, webdriver_websocket) as atdriver_websocket:
                send_webdriver = create_send('WebDriver BiDi', webdriver_websocket)
                send_atdriver = create_send('AT Driver', atdriver_websocket)
                host, port = atdriver_websocket.remote_address

                response = await send_webdriver(
                    'session.new', {'capabilities': {}}
                )

                response = await send_atdriver(
                    'session.new', {}
                )

                response = await send_webdriver(
                    'browsingContext.create', {'type': 'window'}
                )
                for test in tests:
                    url = f'http://{webserver_url}/{test}?at-driver={host}:{port}'

                    await send_webdriver(
                        'browsingContext.navigate',
                        {
                            'context': response['context'],
                            'url': url,
                        }
                    )

                    await results_queue.get()

    print(results_queue.collected)

    for test_result in results_queue.collected:
        for subtest_result in test_result:
            if subtest_result['status'] != 'PASS':
                return 1
    return 0

if __name__ == '__main__':

    parser = argparse.ArgumentParser(
        description=main.__doc__,
        formatter_class=Formatter,
        epilog=EXAMPLE_USAGE
    )
    parser.add_argument(
        '--at-driver-host',
        help='''
            the URL at which the AT Driver server under test is listening; use
            the value "reference-implementation" to run the tests against a
            reference implementation
        ''',
        required=True,
        type=str,
    )
    parser.add_argument(
        '--log-level',
        help='''
            the logging level
        ''',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='WARNING',
    )
    parser.add_argument(
        'tests',
        help='''
            the tests to run
        ''',
        nargs='+'
    )

    sys.exit(asyncio.run(main(**vars(parser.parse_args()))))
