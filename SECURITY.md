# Security policy

## Supported versions

Only `main` and the latest release are supported. This is a single-maintainer fork of the Basalt
inference engine, with no LTS branches.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private reporting instead:

1. Open the **Security** tab and click **Report a vulnerability**, or go directly to
   <https://github.com/ildargiv/basalt-3060-12gb/security/advisories/new>.
2. Say what you ran (command, config, model pack), the version or commit, and what happens.
   A proof of concept or the crashing input helps.

You can expect an initial reply within 7 days. The fix, or a mitigation plan, then follows in the
same advisory, and the advisory is published once a release carries the fix.

## Scope

In scope:

- the engine (`src/`, `include/`) and the Python server (`serve/`);
- the scripts, the converter (`tools/convert/`) and the site.

Out of scope:

- model weights and the Hugging Face pack: report those to the model's publisher;
- engine bugs that come from upstream [`jesdga95/basalt`](https://github.com/jesdga95/basalt)
  itself: they are filed upstream (a public issue is fine there);
- anything that needs the attacker to already run code on the machine;
- resource exhaustion from a client or config you set up yourself (a huge context, `parallel`
  requests): that is a known limit, see the README.
