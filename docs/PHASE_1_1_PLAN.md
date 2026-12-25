# Phase 1.1 plan: stabilization

Stacked on `phase-1-language-prototype` (PR #1) until that PR is merged.

## Semantic warnings (`semantic.py`)
Runs after parsing, before execution. Reports line and column.
- Undefined name (read or assignment), including in code that never runs.
- Name used before its declaration in the same function or top level.
- Name declared twice in one block.
- A function may use an outer name that is declared later.

Default: warnings go to stderr and the program runs as before.
Strict (`--strict`): any warning is an error and nothing runs.

## Runtime limits
| Limit | Default | Option |
|---|---|---|
| Executed steps (statements and loop checks) | 10,000,000 | `--max-steps N`, 0 = no limit |
| Call depth | 200 (unchanged) | `--max-depth N` |
| String length | 1,000,000 characters | library only |
| Integer size | 100,000 bits | library only |

## Compatibility
Valid programs keep the same output. Two changes can affect old programs:
warnings may appear on stderr, and very long runs or very large values now stop.

## Other
Clearer errors for invisible characters; fuzz test that only `AshError` escapes;
analysis is iterative so long expressions cannot overflow Python's stack.

## Not in scope
Paninian rules, new syntax, static types.
