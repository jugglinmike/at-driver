#!/usr/bin/env python3

import argparse
import asyncio
from contextlib import asynccontextmanager
import logging
import os
import sys
import time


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

async def main(at_driver_host, tests):
    # TODO: implement test-running
    # 1. start webdriver
    # 2. create session
    # 3. for each test:
    #    1. navigate to test
    #    2. collect results
    # 4. close webdriver
    # 5. report results

    async with start_webserver(8000) as webserver_url:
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
                    await asyncio.sleep(5)

if __name__ == '__main__':
    logging.basicConfig(level=os.environ.get('LOGLEVEL', 'INFO').upper())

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
        'tests',
        help='''
            the tests to run
        ''',
        nargs='+'
    )

    sys.exit(asyncio.run(main(**vars(parser.parse_args()))))
