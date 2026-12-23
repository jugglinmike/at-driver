'use strict';

class TimeoutError extends Error {
  constructor() {
    super(`Timed out after ${TIMEOUT_MILLISECONDS} milliseconds`);
  }
}

class AssertionError extends Error {
  constructor(userMessage, expectation) {
    const message = userMessage ?
      `${userMessage} (${expectation})` : expectation;

    super(message);
  }
}
const TIMEOUT_MILLISECONDS = 5 * 1000;
const atDriverAuthority = new URLSearchParams(location.search).get('at-driver');

const onReady = () => {
  const ws = new WebSocket(`ws://${atDriverAuthority}`);
  const wsReady = new Promise((resolve, reject) => {
    const onOpen = () => {
      resolve();
      ws.removeEventListener('open', onOpen);
      ws.removeEventListener('error', onError);
    };
    const onError = () => {
      reject();
      ws.removeEventListener('open', onOpen);
      ws.removeEventListener('error', onError);
    };
    ws.addEventListener('open', onOpen);
    ws.addEventListener('error', onError);
  });
  const domReady = new Promise((resolve) => {
    document.addEventListener('DOMContentLoaded', resolve);
  });

  return Promise.all([wsReady, domReady]).then(() => ws);
};

function createTimeout() {
  return new Promise((_, reject) => {
    setTimeout(() => reject(new TimeoutError()), TIMEOUT_MILLISECONDS);
  });
}

{
  const tests = [];
  const runTests = async (ws) => {
    // Reject attempts to define tests asynchronously
    Object.freeze(tests);
    ws.addEventListener('message', (event) => {
      console.log('Message:', event.data);
    });
    const results = [];

    for (const {title, body} of tests) {
      try {
        results.push({title, ...await runTest(ws, body)});
      } catch (error) {
        // TODO report test error
        break;
      }
    }
    // TODO report results

    await fetch('/results', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(results),
    });

    ws.close();
  };

  globalThis.test = async function(title, body) {
    tests.push({title, body});
  }

  const runTest = async (ws, body) => {
    const t = {
      atDriver: {
        send(message) {
          t.atDriver.sendRaw(JSON.stringify(message));
        },
        sendRaw(message) {
          if ([WebSocket.CLOSING, WebSocket.CLOSED].includes(ws.readyState)) {
            throw new Error('WebSocket closed.');
          }
          ws.send(message);
        },
        // TODO: implement
        async userIntent() {},
        // TODO: implement
        async createSession() {},
        once() {
          return new Promise((resolve, reject) => {
            ws.addEventListener('message', function handle(event) {
              ws.removeEventListener('message', handle);
              try {
                resolve(JSON.parse(event.data));
              } catch (error) {
                reject(error);
              }
            });
          });
        },
        // TODO: implement
        on() {},
      },
      pause(duration) {
        return new Promise((resolve) => setTimeout(resolve, duration));
      },
    };

    try {
      await Promise.race([body(t), createTimeout()]);
      return { status: 'PASS' };
    } catch (error) {
      return { status: 'FAIL', message: error.message };
    } finally {
      // TODO: unsubscribe listeners
    }
  };

  onReady().then(runTests);
}

function assert(value, message) {
  if (!value) {
    throw new AssertionError(
      message, `expected a truthy value but observed ${value}"`
    );
  }
}

assert.equal = function(a, b, message) {
  if (!Object.is(a, b)) {
    throw new AssertionError(message, `expected "${a}" to equal "${b}"`);
  }
};

assert.object = function(value, message) {
  if (!value) {
    throw new AssertionError(
      message, 'expected an object but observerd a falsey value'
    );
  }
  if (typeof value !== 'object') {
    throw new AssertionError(
      message, `expected an object but observed a ${typeof value}`
    );
  }
};
