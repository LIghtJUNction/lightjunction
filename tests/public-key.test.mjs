import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { AGE_RECIPIENT, GPG_PUBLIC_KEY } from '../src/public-key.ts';

const read = (path) => readFileSync(new URL(path, import.meta.url), 'utf8');

test('downloadable age recipient matches the configured public key', () => {
    // A plain, newline-terminated recipient file works directly with age -R.
    assert.equal(read('../public/age-recipients.txt'), `${AGE_RECIPIENT}\n`);
});

test('contact instructions link to the current age recipient', () => {
    const markdown = read('../README.md');
    assert.ok(markdown.includes('(public/age-recipients.txt)'));
    assert.ok(read('../SECURITY.md').includes('(public/age-recipients.txt)'));
    assert.ok(read('../index.html').includes('age -R age-recipients.txt -o message.txt.age message.txt'));
    for (const protocol of ['age', 'gpg']) {
        assert.ok(markdown.includes(
            `lightjunction encrypt ${protocol} --input message.txt --output message.txt.${protocol}`,
        ));
    }
});

test('website downloads and the published CLI carry identical public keys', () => {
    assert.equal(read('../pubkey.asc').trim(), GPG_PUBLIC_KEY.trim());
    assert.equal(read('../cli/keys/pubkey.asc').trim(), GPG_PUBLIC_KEY.trim());
    assert.equal(read('../cli/keys/age-recipients.txt').trim(), AGE_RECIPIENT);
});
