# tls

What a server has to say for a browser to call its page secure. A phone gives a page the graphics
card (WebGPU), the sensors and the pads only over such a line, so `orbit phone` needs one on the
own network.

```orion
edit line = new_tls(certificate, key_path, openssl)
loop while not tls_is_shut(line):
    heard = tls_take(edit line, recv(call, 65536))
    _ = send_raw(call, heard.reply)                      # what the line itself has to say
    if heard.said is not "": _ = send_raw(call, tls_say(edit line, answer_to(heard.said)))
```

It is a state you carry, not a socket: you hand it the bytes that came and send the bytes it
answers, so it works with whatever waits for many lines at once.

TLS 1.3 (RFC 8446), server only, one way through it: x25519, ChaCha20-Poly1305, SHA-256 and a P-256
certificate. Every browser since 2018 knows it. The signature with the certificate's key is made by the `openssl`
program, whose path you give; Git for Windows brings one.

**Not for a server on the internet.** How long a sum takes may say something of the key here, there is no
taking up of an old line, and the certificate is not read: you say what it is. For trying things on the own
network that is enough.

`chacha20`, `poly1305` and `x25519` are public too and proven against the numbers in RFC 8439 and
RFC 7748. The whole line is proven by `tools/phone_test.sh`.
