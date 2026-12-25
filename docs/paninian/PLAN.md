# Paninian engine plan

No code until the gate below is passed. The engine stays independent of the
`.ash` interpreter.

## Gate
- [ ] Śiva Sūtra text and markers checked against at least one scholarly edition
- [ ] Reading of sutra 1.1.71 and marker exclusion confirmed from that edition
- [ ] Owner approves the handling of the ण् ambiguity

## Layout
    src/paninian_engine/corpus.py    data only, with source and status per entry
    src/paninian_engine/resolver.py  algorithm only
    tests/paninian/                  includes __init__.py so discovery finds it

## Proposed behaviour (engineering decisions)
- Input is a start sound and a marker; output is the ordered sounds and a trace
  naming each sutra crossed and each marker skipped.
- Where more than one reading exists, return every candidate, labelled. Never
  pick one silently.

## Planned tests
| Input | Expected |
|---|---|
| अ + च् | अ इ उ ऋ ऌ ए ओ ऐ औ |
| इ + क् | इ उ ऋ ऌ |
| य + ण् | य व र ल |
| ह + ल् | all consonants once each; trace shows both ह positions |
| अ + ण् | two candidates |
| marker before the start sound | error |
| unknown sound or marker | error |
| marker given as the start | error |
