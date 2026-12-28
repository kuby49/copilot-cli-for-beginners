const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const { handleLogin } = require('../login');

describe('handleLogin', () => {
  it('rejects missing or blank credentials without making a request', async (t) => {
    const fetch = t.mock.method(globalThis, 'fetch');

    for (const [email, password] of [
      ['', 'password'], ['  ', 'password'], [null, 'password'], [123, 'password'],
      ['user@example.com', ''], ['user@example.com', '  '],
      ['user@example.com', 123]
    ]) {
      await assert.rejects(handleLogin(email, password), {
        message: 'Email and password are required'
      });
    }

    assert.equal(fetch.mock.callCount(), 0);
  });

  it('rejects malformed email addresses without making a request', async (t) => {
    const fetch = t.mock.method(globalThis, 'fetch');

    for (const email of ['user', 'user@', '@example.com', 'user name@example.com']) {
      await assert.rejects(handleLogin(email, 'password'), {
        message: 'Enter a valid email address'
      });
    }

    assert.equal(fetch.mock.callCount(), 0);
  });

  it('submits a trimmed email and preserves the password and login result', async (t) => {
    const user = { id: 1, name: 'Reader' };
    const fetch = t.mock.method(globalThis, 'fetch', async () => ({
      ok: true,
      json: async () => ({ token: 'test-token', user })
    }));
    const previousStorage = globalThis.localStorage;
    const values = {};
    globalThis.localStorage = { setItem: (key, value) => { values[key] = value; } };
    t.after(() => {
      if (previousStorage === undefined) delete globalThis.localStorage;
      else globalThis.localStorage = previousStorage;
    });

    assert.deepEqual(await handleLogin(' user@example.com ', ' password '), user);
    assert.equal(fetch.mock.callCount(), 1);
    const [url, options] = fetch.mock.calls[0].arguments;
    assert.equal(url, '/api/auth/login');
    assert.equal(options.method, 'POST');
    assert.deepEqual(JSON.parse(options.body), {
      email: 'user@example.com',
      password: ' password '
    });
    assert.equal(values.authToken, 'test-token');
    assert.deepEqual(JSON.parse(values.user), user);
  });

  it('preserves the error returned for unsuccessful login', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => ({
      ok: false,
      json: async () => ({ message: 'Invalid credentials' })
    }));

    await assert.rejects(handleLogin('user@example.com', 'password'), {
      message: 'Invalid credentials'
    });
  });
});
