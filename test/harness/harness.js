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
  const websocket = new WebSocket(`ws://${atDriverAuthority}`);
  const wsReady = new Promise((resolve, reject) => {
    const onOpen = () => {
      resolve();
      websocket.removeEventListener('open', onOpen);
      websocket.removeEventListener('error', onError);
    };
    const onError = () => {
      reject();
      websocket.removeEventListener('open', onOpen);
      websocket.removeEventListener('error', onError);
    };
    websocket.addEventListener('open', onOpen);
    websocket.addEventListener('error', onError);
  });
  const domReady = new Promise((resolve) => {
    document.addEventListener('DOMContentLoaded', resolve);
  });

  return Promise.all([wsReady, domReady]).then(() => websocket);
};

function createTimeout() {
  return new Promise((_, reject) => {
    setTimeout(() => reject(new TimeoutError()), TIMEOUT_MILLISECONDS);
  });
}

{
  const tests = [];
  const runTests = async (websocket) => {
    // Reject attempts to define tests asynchronously
    Object.freeze(tests);
    websocket.addEventListener('message', (event) => {
      console.log('Message:', event.data);
    });
    const results = [];

    for (const {title, body} of tests) {
      try {
        results.push({title, ...await runTest(websocket, body)});
      } catch (error) {
        // TODO report test error
        break;
      }
    }

    await fetch('/results', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(results),
    });

    websocket.close();
  };

  globalThis.test = async function(title, body) {
    tests.push({title, body});
  }

  const runTest = async (websocket, body) => {
    const t = {
      atDriver: {
        send(message) {
          t.atDriver.sendRaw(JSON.stringify(message));
        },
        sendRaw(message) {
          if ([WebSocket.CLOSING, WebSocket.CLOSED].includes(websocket.readyState)) {
            throw new Error('WebSocket closed.');
          }
          websocket.send(message);
        },
        // TODO: implement
        async userIntent() {},
        // TODO: implement
        async createSession() {},
        once() {
          return new Promise((resolve, reject) => {
            websocket.addEventListener('message', function handle(event) {
              websocket.removeEventListener('message', handle);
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
