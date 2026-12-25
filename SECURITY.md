# Security

This prototype is **not a sandbox**. Step, depth, string and integer limits stop
common runaway programs, but they do not bound total memory or running time: one
step can be expensive, many values can add up, and `--max-steps 0` removes the
step limit. Run untrusted `.ash` files only with operating-system limits.

Strings and comments may contain invisible or bidirectional control characters that
change how code looks. Review untrusted source with them made visible.

Report vulnerabilities privately through GitHub's "Report a vulnerability" button
if it is enabled for this repository; otherwise contact the repository owner.
