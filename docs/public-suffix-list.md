# public-suffix-list — WHY / WHAT / HOW

## WHY (system)
Registrable-domain, cookie-scope and same-site decisions are silently wrong when made from a
plain TLD list: the real rules include wildcards (`*.bd`) and exceptions (`!www.ck`) that only
the Public Suffix List carries. The full list canonicalises to **285,913 B** (gzip-9 **48,667 B**,
brotli-11 **39,148 B**) vs **351,718 B** upstream — small enough to evaluate 100% in-browser.

## The flow the tables serve
```
hostname ──► public_suffixes (longest matching rule; wildcard = +1 label; exception prevails)
         ──► public suffix ──► registrable domain = suffix + 1 label
```

## Tables (upstream VERSION 2026-12-11_12-59-20_UTC, COMMIT c8a571a2926a4f3c2d414b901c65e97a4fa4ad15)
| Table | Rows | WHY (role) |
|---|---:|---|
| `public_suffixes` | 10,590 | Every suffix rule: ICANN 6,953 + PRIVATE 3,637; plain 10,256, wildcard 326, exception 8 |

## Per-table WHY / WHAT / HOW
### `public_suffixes`
- **WHY:** the rule set the publicsuffix.org algorithm evaluates; order is upstream order (proof gate checks the entry list exactly, in order).
- **WHAT:** source = `public_suffix_list.dat` (https://publicsuffix.org/list/public_suffix_list.dat — **this URL only**, per the file's own header; sha256 `0907e7d7…5944`); rows = 10,590;
  columns: `suffix` (text: rule as written, e.g. `com.ac`, `*.bd`, `!www.ck`), `section` (text: `ICANN`|`PRIVATE`), `kind` (text: `plain`|`wildcard`|`exception`).
- **HOW:** longest-match evaluation per https://publicsuffix.org/list/ · CLI: `dev-reference-rulite public-suffix www.example.co.uk` → suffix `co.uk`, registrable `example.co.uk` · MCP: `rulite.execute {"op": "public_suffix", "arguments": {"hostname": "www.example.co.uk"}}` (namespace `dev-reference.public-suffix-list.*`)
- **Caveats:** upstream `//` comments and section headers are metadata, not entries — VERSION/COMMIT live in the snapshot manifest; IDN rules are stored as written upstream (punycode/UTF-8 as published).

## Worked example (all three surfaces agree)
Search `co.uk` → operation `public_suffix` → CLI above → `co.uk` / `example.co.uk`.

## Honest limits
- Same Q3/Q4 status as mime-db (MCP loader; tiny-source rulite measurement pending).
- MPL-2.0 share-alike tier: PSL assets ship in separate releases, never bundled with clean-tier assets.
