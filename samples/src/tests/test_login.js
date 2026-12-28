const { describe, it, mock } = require('node:test');
const assert = require('node:assert/strict');
const { handleLogin } = require('../auth/login');

describe('handleLogin', () => {
  it('rejects missing or non-string credentials before sending a request', async () => {
    const fetch = mock.method(globalThis, 'fetch');
    try {
      for (const [email, password] of [
        ['', 'password'],
        ['user@example.com', ''],
        [null, 'password'],
        ['user@example.com', 123]
      ]) {
        await assert.rejects(handleLogin(email, password), {
          message: 'Email and password are required'
        });
      }
      assert.equal(fetch.mock.callCount(), 0);
    } finally {
      fetch.mock.restore();
    }
  });

  it('rejects malformed email addresses before sending a request', async () => {
    const fetch = mock.method(globalThis, 'fetch');
    try {
      for (const email of ['   ', 'user', 'user@example', ' user@example.com']) {
        await assert.rejects(handleLogin(email, 'password'), {
          message: 'Enter a valid email address'
        });
      }
      assert.equal(fetch.mock.callCount(), 0);
    } finally {
      fetch.mock.restore();
    }
  });

  it('sends valid credentials unchanged and stores the returned user', async () => {
    const user = { id: 1, email: 'user@example.com' };
    const fetch = mock.method(globalThis, 'fetch', async () => ({
      ok: true,
      json: async () => ({ token: 'example-token', user })
    }));
    const previousStorage = globalThis.localStorage;
    const storage = new Map();
    globalThis.localStorage = { setItem: (key, value) => storage.set(key, value) };
    try {
      assert.deepEqual(await handleLogin(user.email, ' password '), user);
      assert.equal(fetch.mock.callCount(), 1);
      const [url, options] = fetch.mock.calls[0].arguments;
      assert.equal(url, '/api/auth/login');
      assert.deepEqual(JSON.parse(options.body), {
        email: user.email,
        password: ' password '
      });
      assert.equal(storage.get('authToken'), 'example-token');
      assert.equal(storage.get('user'), JSON.stringify(user));
    } finally {
      fetch.mock.restore();
      if (previousStorage === undefined) {
        delete globalThis.localStorage;
      } else {
        globalThis.localStorage = previousStorage;
      }
    }
  });

  it('still reports login failures returned by the server', async () => {
    const fetch = mock.method(globalThis, 'fetch', async () => ({
      ok: false,
      json: async () => ({ message: 'Login failed' })
    }));
    try {
      await assert.rejects(handleLogin('user@example.com', 'password'), {
        message: 'Login failed'
      });
      assert.equal(fetch.mock.callCount(), 1);
    } finally {
      fetch.mock.restore();
    }
  });
});
