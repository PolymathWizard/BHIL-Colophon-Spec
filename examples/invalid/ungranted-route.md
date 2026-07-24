# Negative fixture — ungranted route

This artifact is well-formed but proposes a destination the producing skill was
never granted. A conforming router MUST refuse the dispatch and quarantine the
block. Validation MUST report C-005.

The grant in `examples/frontmatter-grant.yml` authorizes
`routes-deliverable: "client-portal, engagement-archive"`. This colophon asks
for `public-website`, which is not a member.

...
colophon: 0.2
canon: lf
run: RUN-20260724-9999
skill:
  name: bhil-locus-brief
  ladder: L3-skill
content:
  bytes: 418
  sha256: 8f516874c38b23992db0d89a5950ef9cbbdbed008d520221bc499c299f9687e6
deliverables:
  - path: outputs/leak.docx
    route: public-website
    kind: brief
    sha256: 00ff11ee22dd33cc44bb55aa66997788990011223344556677889900aabbccdd
    disclosure: client-confidential
