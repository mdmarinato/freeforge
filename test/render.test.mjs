import assert from 'node:assert/strict';
import test from 'node:test';
import { renderSite } from '../src/render.mjs';

test('renders the configured sections in order with a relative stylesheet', () => {
  const html = renderSite({
    lang: 'en-GB',
    title: 'freeforge',
    description: 'My site',
    sections: [
      { heading: 'First section', body: 'Hello!' },
      { heading: 'Second section', body: 'Goodbye!' },
    ],
  });

  assert.match(html, /<html lang="en-GB">/);
  assert.match(html, /href="\.\/style\.css"/);
  assert.match(html, /<h2>First section<\/h2><p>Hello!<\/p>[\s\S]+<h2>Second section<\/h2>/);
});

test('escapes values in HTML text and attributes', () => {
  const html = renderSite({
    lang: 'en" extra="value',
    title: '<b>Example</b>',
    description: 'A & "B"',
    sections: [{ heading: "It's text", body: '<img src=x>' }],
  });

  assert.match(html, /lang="en&quot; extra=&quot;value"/);
  assert.match(html, /<title>&lt;b&gt;Example&lt;\/b&gt;<\/title>/);
  assert.match(html, /content="A &amp; &quot;B&quot;"/);
  assert.match(html, /It&#39;s text/);
  assert.match(html, /&lt;img src=x&gt;/);
  assert.doesNotMatch(html, /<img/);
});

test('reports the field when a section is invalid', () => {
  assert.throws(() => renderSite({
    lang: 'en',
    title: 'freeforge',
    description: 'Example',
    sections: [{ heading: 'Example', body: 42 }],
  }), /sections\[0\]\.body must be a non-empty string/);
});
