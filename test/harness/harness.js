'use strict';

class AssertionError extends Error {}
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
    document.addEventListener('load', resolve);
  });

  return Promise.all([wsReady, domRead]).then(() => ws);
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

    for (const {title, body} of tests) {
      try {
        await runTest(title, body);
      } catch (error) {
        // TODO report test error
        break;
      }
    }
    // TODO report results
  };

  async function test(title, body) {
    tests.push({title, body});
  }

  const runTest = async (title, body) => {
    const t = {
      atDriver: {
        async send(message) {
          ws.send(JSON.stringify(message));
        },
        // TODO: implement
        async userIntent() {},
        // TODO: implement
        async createSession() {},
        once() {
          return new Promise((resolve) => {
            ws.addEventListener('message', function handle(event) {
              ws.removeEventListener('message', handle);
              resolve(event.data);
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
      // TODO: count pass
    } catch (error) {
      // TODO: count failure
    } finally {
      // TODO: unsubscribe listeners
    }
  };

  onReady().then(runTests);
}

function assert(value, message) {
  if (!value) {
    // TODO: write message
    throw new AssertionError();
  }
}

assert.equal = function(a, b, message) {
  if (!Object.is(a, b)) {
    // TODO: write message
    throw new AssertionError();
  }
};

assert.object = function(value, message) {
  if (!value) {
    // TODO: write message
    throw new AssertionError();
  }
  if (typeof value !== 'object') {
    // TODO: write message
    throw new AssertionError();
  }
};
