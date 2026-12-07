import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.js';
import { personalPortfolio } from './personal-portfolio.js';

for (const [legacy, destination] of Object.entries(personalPortfolio)) {
  test('preserves the destination and query for ' + legacy, async () => {
    for (const suffix of ['', '/', '.html', '/index.html']) {
      const url = 'http://www.askfortask.co.uk' + legacy.slice(0, -1) + suffix + '?ref=saved';
      const response = await worker.fetch(new Request(url), {});
      const expected = new URL(destination);
      expected.search = '?ref=saved';
      assert.equal(response.status, 301);
      assert.equal(response.headers.get('Location'), expected.href);
    }
  });
}
