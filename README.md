# rattle-bench

Experiments on [Rattle](https://github.com/anthropics/rattle), Anthropic's Rust-like language whose programs carry
machine-checked proofs. The question behind them: when an AI model writes the code, what does the prover catch?

**Results are in [FINDINGS.md](FINDINGS.md).** The short version:

- **Benchmark.** Three Claude models wrote 22 functions against fixed contracts, once accepted on "builds and runs" and
  once on "the compiler proves it". 336 runs: every answer was correct in both arms. The prover had no bug to catch.
- **What tripped the models was the proof notation.** All 18 refusals in the harder run were of correct code, caused by
  optional `prove!` hints written the way Rust is written (`<=`, `as u128`, negative numerals, `u32::MAX`).
- **Famous bugs in a few lines.** Models of the Java binary search midpoint, Heartbleed, the Bitcoin value overflow and
  the Boeing 787 counter are each refused by the prover, and their fixes prove.
  Try them at [rattleplayground.dev](https://rattleplayground.dev/#bug-heartbleed), under "Famous bugs".
- **A proof covers only what was asked for.** An unannotated file with an overflow in it comes back proved. One line,
  `#![total]`, makes the compiler check every function in the file.

Everything here ran on rattle-foundation/rattle 0.1.0-preview.3. These are models a few lines long and a benchmark of
single functions: read the limits in FINDINGS.md before quoting a number.

## What is here

| | |
|---|---|
| `tasks.py` | The 22 tasks: an English statement, a fixed signature and contract, a reference body, the natural mistake, and hidden inputs with their right answers |
| `check_tasks.py` | Checks the tasks themselves: the reference proves and passes, the mistake runs unproved, is refused by the prover, and fails a hidden input |
| `run.py` | The benchmark: each model, each task, both arms, up to five rounds with the compiler's message sent back |
| `results/` | Every run: the bodies each model wrote, what the compiler said, and the verdict on hidden inputs |
| `bugs/` | The famous bugs, each as `bug.rt` and `fix.rt`, and a Log4Shell-shaped rule enforced by a contract |
| `compiler.py`, `model.py` | How the compiler and the models are called |

## Running it

Rattle runs on x86-64 Linux only, so `compiler.py` sends each program to a copy of the
[Rattle playground](https://rattleplayground.dev)'s compiler function on AWS Lambda. To run the benchmark yourself,
replace `ask` in `compiler.py` with a call to your own compiler: it takes a program and a mode (`prove` or `fast`)
and returns whether it proved, what it printed, and the compiler's messages.

`model.py` calls Claude through the Claude Code command line (`claude -p`) with no tools and its own system prompt.
Swap in any model that takes a system prompt and a message.

```
python3 check_tasks.py hard          # the tasks are sound
python3 run.py --set hard --models haiku sonnet opus --repeats 3 --out results/hard.jsonl
```

## Licence

MIT, see [LICENSE](LICENSE). The proof files in `bugs/log4shell/` follow the loop example in Rattle's reference,
which is Copyright 2026 Anthropic PBC under Apache-2.0.

## Not affiliated

An independent project. Not affiliated with or endorsed by Anthropic or the Rattle Foundation.
