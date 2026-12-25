# Security

This prototype is **not a sandbox**. Programs can loop forever or use large amounts
of memory, so run untrusted `.ash` files only with operating-system limits.

Strings and comments may contain invisible or bidirectional control characters that
change how code looks. Review untrusted source with them made visible.

Report vulnerabilities privately through GitHub's "Report a vulnerability" button
if it is enabled for this repository; otherwise contact the repository owner.
