# Findings so far

What has been measured about Rattle with this repo and the playground, 26 to 27 December 2026. Every number here
comes from a run whose results are in `results/` or whose source is in `bugs/`. Where something was not tested, it says so.

Compiler: rattle-foundation/rattle 0.1.0-preview.3 (commit 5e4eded2ac55), on the AWS Lambda `rattle-bench` (10 GB).
Models: Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6, called through `claude -p` with no tools and our own system prompt.

## 1. Benchmark: does proving stop a model's mistakes?

**Setup.** A model is given a task in English and a function's signature and contract, both fixed by us, and writes
only the body. Two arms see the same words. Plain arm: accepted when it builds and a sample call runs. Proved arm:
accepted only when the compiler proves it. Up to five rounds, with the compiler's message sent back. Every accepted
answer is then run on hidden awkward inputs. An "escaped bug" is an accepted answer that gets one wrong.

Before any model ran, every task was checked (`check_tasks.py`): its reference body proves and passes the hidden
inputs, and its "natural mistake" body builds and runs unproved, is refused by the prover, and fails a hidden input.

| Run | Tasks | Models | Runs | Correct, plain arm | Correct, proved arm | Escaped bugs | Model cost at list price |
|---|---|---|---|---|---|---|---|
| Pilot (`results/pilot.jsonl`) | 10 easy | Haiku, Sonnet | 120 | 60 of 60 | 60 of 60 | 0 | $0.22 |
| Harder (`results/hard.jsonl`) | 12 hard | Haiku, Sonnet, Opus | 216 | 108 of 108 | 108 of 108 | 0 | $1.33 |

**Finding: no difference between the arms.** Across 336 runs every accepted answer was correct, and every run ended
accepted. The prover caught no real bug because the models wrote none, even on traps that only extreme inputs spring
(overflow in a page count, a percentage of a u64, a fee in basis points, `i32::MIN`).

**Finding: the prover's refusals were all of correct code.** In the proved arm 1 answer was refused in the pilot and
18 in the harder run. All 18 were run on the hidden inputs and all passed (`results/hard-rejected.json`). The cause
each time was an optional `prove! { ... }` hint written in Rust notation that the proof language does not accept:

- `<=`, `==` and `&&` (it wants `≤`, `≡`)
- `amount as u128` inside a hint
- negative numerals such as `-2147483648`, and `u32::MAX`
- `sum@`, a notation from another verifier

Every one was fixed within two more rounds. The pilot's single refusal was a correct bit-trick midpoint,
`(a & b) + ((a ^ b) >> 1)`, which the default tactic could not follow.

**Limits of this result.**
- The contract was handed to the model. It spells out the edge cases, and writing it is arguably the hard part.
- The traps are textbook ones.
- Three repeats a cell shows a pattern; it does not rule out rare slips.
- The pilot's prompt reminded both arms that overflow panics. The harder run removed that line, and the result held.
- On a few runs `sonnet` and `opus` resolved to the previous version (5 and 6 of 72); the results record the exact model.
- Run through Claude Code on a subscription, not the bare API.

**Not tested.** A model writing its own contracts; a whole service; weaker or non-Claude models; loops that need invariants.

## 2. Famous bugs, modelled in a few lines

Each is a simplified model of the mistake, not the original code. `bugs/<name>/bug.rt` builds and runs without proofs
and is refused by the prover; `fix.rt` proves. The only contract most need is `#[total]`.

| Bug | Buggy version | Fixed version | What the compiler names |
|---|---|---|---|
| Java binary search midpoint (reported 2006) | refused | proves | `add-allowed`: `low + high` may reach 2^32 |
| Heartbleed (2014) | refused | proves | the slice `payload[..claimed]` may pass the end |
| Bitcoin value overflow (2010) | refused | proves | `add-allowed`: `a + b` may reach 2^64 |
| Boeing 787 generator counter (2015) | refused | proves | `add-allowed`: `hundredths + 1` may not fit 32 bits |
| Ariane 5 (1996) | refused, see below | not written | the `unwrap` of a failed conversion |
| Zune leap year (2008) | refused | not written | asks for a measure that shrinks each time round the loop |

- **Ariane 5 caveat.** Written as `bias as i16` the buggy code PROVES: `as` wraps silently and the prover accepts it.
  It is refused only as `i16::try_from(bias).unwrap()`. Converting a float with `as` also proves.
- **Zune.** The endless loop is refused, but the proof that the fixed loop ends has not been written.
- **History.** Each bug's outline was checked against a source on 29 December (`bugs/README.md`). Two details are
  inference, not record: the width and unit of the Boeing counter, and the exact sum that overflowed in Bitcoin.

**What can be claimed.** "Written in Rattle and required to prove, this mistake does not compile." Not: "Rattle would
have prevented Heartbleed". The originals were C, C++, Java and Ada, and these are models a few lines long.

## 3. A Log4Shell-shaped rule, with today's language

`bugs/log4shell/`. A stand-in for the dangerous lookup carries `requires { specs.dollars text.now ≡ 0 }`: it may only
be given text with no `$`. A logger that passes its message straight in is refused, with the goal `expand-requires`
on the line of the call. A logger that counts the `$` first, and calls the lookup only when there are none, proves
and runs. It needs a spec (`specs/Lib.antt`) and a loop invariant (`proofs/Invariants.antt`).

So the rule "outside text never reaches the lookup unchecked" can be enforced by the compiler today, as a library
pattern. It is not evidence that Rattle would have stopped Log4Shell: nothing was caught until the contract was
written, and Log4j's authors meant the feature to exist.

## 4. The caveat that runs through all of it

A proof covers only what was asked for. Without `#[total]` a function is not checked for panics at all, and every bug
in section 2 builds and runs. Without a contract nothing is said about being right. Whether a model, left to write
its own contracts, leaves rules out is the open question, and is what the next experiment is for (section 6).

**One line forces the panic check on a whole file** (tested 28 December). The same three-line function, `h + 1` on an
`i32`, with nothing on the function itself:

| First lines of the file | Prove | Plain build |
|---|---|---|
| `#![dialect(Rust)]` only | **proves** | runs |
| plus `#![total]` | refused: `add-allowed`, line 6 | runs |
| plus `#![never_panics]` | refused: `add-allowed`, line 6 | runs |

So a harness can add `#![total]` itself and reject any answer that removes it, and a model can no longer forget the
annotation. Rattle's own core library starts with that line. The first row is the caveat at its plainest: an
unannotated file with an overflow in it comes back PROVED, because nothing was asked.

## 5. What else the work turned up

- **A file-handle leak in the playground's backend.** `run_command` left three files open per command, so a container
  failed every request after about 340 commands. Found when the pilot lost 75 of 120 runs. Fixed (rattle-playground
  commit 89f79b5), checked with 420 builds in a row on one container, and deployed to the live site on 26 December.
- **Contracts over signed integers need a notation of their own.** `lo ≤ hi` on `i32` fails with "expected type ℕ, but
  this has type ℤ", and numerals have no meaning at ℤ. Four tasks therefore promise only `#[total]`.
- **What preview 3 does prove with the default tactic alone:** widening casts, `u128` arithmetic, slicing, `%`, and
  comparisons, in single functions without loops.
- **Timings:** a proof takes 6 to 12 seconds on 10 GB, a plain build about half a second.

## 6. Next

- A larger experiment: a small service built from a plain-English spec, where the model writes its own contracts.
  Its spec and attack list are written and held back until it has run, so that no model sees them first.
  Stopping rule: if plain builds come back clean again, publish the null result.
- Report the proof-notation refusals (section 1) to the Rattle Foundation, with the examples.
- Finish Zune; decide on Ariane; check each bug's history; then a "Famous bugs" group on the playground.
