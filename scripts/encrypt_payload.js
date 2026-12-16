// stdin: {plain, secret}  ->  stdout: {salt, iv, ct} (base64). PBKDF2-SHA256 250k + AES-256-GCM
const c = require('crypto').webcrypto;
let s = ''; process.stdin.on('data', d => s += d).on('end', async () => {
  const {plain, secret} = JSON.parse(s), e = new TextEncoder();
  const salt = c.getRandomValues(new Uint8Array(16)), iv = c.getRandomValues(new Uint8Array(12));
  const km = await c.subtle.importKey('raw', e.encode(secret), 'PBKDF2', false, ['deriveKey']);
  const key = await c.subtle.deriveKey({name: 'PBKDF2', salt, iterations: 250000, hash: 'SHA-256'}, km, {name: 'AES-GCM', length: 256}, false, ['encrypt']);
  const ct = new Uint8Array(await c.subtle.encrypt({name: 'AES-GCM', iv}, key, e.encode(plain)));
  const b = a => Buffer.from(a).toString('base64');
  process.stdout.write(JSON.stringify({salt: b(salt), iv: b(iv), ct: b(ct)}));
});
