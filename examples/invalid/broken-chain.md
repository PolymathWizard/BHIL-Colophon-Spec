# Negative fixture — broken chain

Block 0 records a `content.sha256` that does not match the body bytes, which is
what a post-hoc body edit looks like. Validation MUST report C-011.

Editing the body invalidates everything. That is the whole point of the seal.

...
colophon: 0.2
canon: lf
run: RUN-20260724-8888
skill:
  name: bhil-locus-brief
content:
  bytes: 99999
  sha256: deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef
