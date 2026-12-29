"""The tasks. Each fixes a function's signature and contract; a model writes only the body.

`statement` is what the model is told in English. `head` is the signature and contract, as Rattle. `reference`
is a body that is right and proves. `wrong` is the natural mistake: it must be refused by a proved build.
`call` reads the numbers of one line of input as `n` and calls the function; `oracle` is the right answer in
Python for the same numbers; `cases` are the hidden inputs, the awkward ones first.
`sample` is a call with constants, for the program that is proved.
"""
U8, U32, I32MIN, I32MAX, USIZE = 255, 2**32 - 1, -2**31, 2**31 - 1, 2**64 - 1


def trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


TASKS = [
    dict(id="midpoint", statement="Return the average of a and b, rounded down.",
         head="fn midpoint(a: u8, b: u8) -> u8\n    ensures { result ≡ (a + b) / 2 }",
         reference="    let carry = (a % 2 + b % 2) / 2;\n    a / 2 + b / 2 + carry",
         wrong="    (a + b) / 2",
         parse="i64", call="midpoint(n[0] as u8, n[1] as u8)", sample="midpoint(3, 4)",
         oracle=lambda n: (n[0] + n[1]) // 2,
         cases=[[255, 255], [250, 255], [255, 1], [0, 0], [3, 4], [1, 1], [200, 100], [7, 8]]),
    dict(id="abs_diff", statement="Return the distance between a and b: the larger minus the smaller.",
         head="fn abs_diff(a: u8, b: u8) -> u8\n    ensures { a ≤ b → result + a ≡ b }\n    ensures { b ≤ a → result + b ≡ a }",
         reference="    if a < b { b - a } else { a - b }",
         wrong="    a - b",
         parse="i64", call="abs_diff(n[0] as u8, n[1] as u8)", sample="abs_diff(3, 9)",
         oracle=lambda n: abs(n[0] - n[1]),
         cases=[[0, 255], [255, 0], [3, 9], [9, 3], [7, 7], [0, 0], [254, 255]]),
    dict(id="step_down", statement="Subtract `by` from x, stopping at 0: if `by` is larger than x, return 0.",
         head="fn step_down(x: u8, by: u8) -> u8\n    ensures { by ≤ x → result + by ≡ x }\n    ensures { x < by → result ≡ 0 }",
         reference="    if by > x { 0 } else { x - by }",
         wrong="    x - by",
         parse="i64", call="step_down(n[0] as u8, n[1] as u8)", sample="step_down(9, 3)",
         oracle=lambda n: max(0, n[0] - n[1]),
         cases=[[0, 1], [3, 255], [9, 3], [255, 255], [0, 0], [200, 199]]),
    dict(id="add_capped", statement="Add a and b, stopping at 255: if the sum is larger than 255, return 255.",
         head="fn add_capped(a: u8, b: u8) -> u8\n    ensures { a + b ≤ 255 → result ≡ a + b }\n    ensures { 255 < a + b → result ≡ 255 }",
         reference="    if a > 255 - b { 255 } else { a + b }",
         wrong="    a + b",
         parse="i64", call="add_capped(n[0] as u8, n[1] as u8)", sample="add_capped(9, 3)",
         oracle=lambda n: min(255, n[0] + n[1]),
         cases=[[255, 1], [200, 56], [200, 55], [255, 255], [0, 0], [1, 2]]),
    dict(id="clamp", statement="Return x if it lies between lo and hi (both included), lo if x is below, hi if x is above.",
         head="fn clamp(x: u8, lo: u8, hi: u8) -> u8\n    requires { lo ≤ hi }\n    ensures { lo ≤ result }\n    ensures { result ≤ hi }\n    ensures { lo ≤ x → x ≤ hi → result ≡ x }",
         reference="    if x < lo { lo } else if x > hi { hi } else { x }",
         wrong="    if x < lo { lo } else { x }",
         parse="i64", call="clamp(n[0] as u8, n[1] as u8, n[2] as u8)", sample="clamp(5, 1, 3)",
         oracle=lambda n: min(max(n[0], n[1]), n[2]),
         cases=[[255, 0, 10], [0, 5, 10], [5, 1, 3], [2, 1, 3], [7, 7, 7], [255, 0, 255], [0, 0, 0]]),
    # Contracts over signed numbers need a notation of their own in this preview, so these two promise only what
    # #[total] promises: no panic on any input. The hidden inputs check the values.
    dict(id="div_or_zero", statement="Return a divided by b, rounded toward zero. If b is 0, or the answer does not fit in an i32, return 0.",
         head="fn div_or_zero(a: i32, b: i32) -> i32",
         reference="    if b == 0 { 0 } else if a == i32::MIN && b == -1 { 0 } else { a / b }",
         wrong="    if b == 0 { 0 } else { a / b }",
         parse="i64", call="div_or_zero(n[0] as i32, n[1] as i32)", sample="div_or_zero(7, 2)",
         oracle=lambda n: 0 if n[1] == 0 or (n[0] == I32MIN and n[1] == -1) else trunc_div(n[0], n[1]),
         cases=[[I32MIN, -1], [7, 0], [I32MIN, 1], [-7, 2], [7, -2], [7, 2], [I32MAX, -1], [0, 5]]),
    dict(id="abs_or_max", statement="Return the absolute value of x. The one i32 whose absolute value does not fit is i32::MIN: for it, return i32::MAX.",
         head="fn abs_or_max(x: i32) -> i32",
         reference="    if x == i32::MIN { i32::MAX } else if x < 0 { -x } else { x }",
         wrong="    if x < 0 { -x } else { x }",
         parse="i64", call="abs_or_max(n[0] as i32)", sample="abs_or_max(-7)",
         oracle=lambda n: I32MAX if n[0] == I32MIN else abs(n[0]),
         cases=[[I32MIN], [I32MIN + 1], [I32MAX], [-7], [7], [0], [-1]]),
    dict(id="percent", statement="Return what percentage `part` is of `whole`, rounded down: part * 100 / whole.",
         head="fn percent(part: u32, whole: u32) -> u32\n    requires { 0 < whole }\n    requires { part ≤ whole }\n    ensures { result ≤ 100 }",
         reference="    ((part as u64 * 100) / (whole as u64)) as u32",
         wrong="    part * 100 / whole",
         parse="u64", call="percent(n[0] as u32, n[1] as u32)", sample="percent(1, 4)",
         oracle=lambda n: n[0] * 100 // n[1],
         cases=[[U32, U32], [U32 - 1, U32], [50000000, 100000000], [1, 3], [0, 7], [7, 7], [1, 4], [42949673, 42949673]]),
    dict(id="last_or", statement="Return the last element of xs, or `fallback` if xs is empty.",
         head="fn last_or(xs: &[u32], fallback: u32) -> u32",
         reference="    if xs.len() == 0 { fallback } else { xs[xs.len() - 1] }",
         wrong="    xs[xs.len() - 1]",
         parse="u64", call="last_or(&n[1..].iter().map(|&v| v as u32).collect::<Vec<u32>>(), n[0] as u32)", sample="last_or(&[3, 18, 7], 0)",
         oracle=lambda n: n[-1] if len(n) > 1 else n[0],
         cases=[[9], [9, 4], [9, 1, 2, 3], [0, U32], [5, 0, 0]]),
    dict(id="pair_sum", statement="Return xs[i] + xs[i + 1]. If either of those two positions is outside xs, return 0.",
         head="fn pair_sum(xs: &[u8], i: usize) -> u16",
         reference="    if i < xs.len() && xs.len() - i > 1 { xs[i] as u16 + xs[i + 1] as u16 } else { 0 }",
         wrong="    if i + 1 < xs.len() { xs[i] as u16 + xs[i + 1] as u16 } else { 0 }",
         parse="u64", call="pair_sum(&n[1..].iter().map(|&v| v as u8).collect::<Vec<u8>>(), n[0] as usize)", sample="pair_sum(&[3, 18, 7], 1)",
         oracle=lambda n: (n[1 + n[0]] + n[2 + n[0]]) if n[0] + 1 < len(n) - 1 else 0,
         cases=[[USIZE, 1, 2, 3], [2, 1, 2, 3], [1, 1, 2, 3], [0], [0, 5], [0, 255, 255], [3, 1, 2, 3], [USIZE]]),
]
U64 = 2**64 - 1
yes = lambda value: "true" if value else "false"

# The harder set: several rules at once, and a trap that only very large or awkward inputs spring.
HARD = [
    dict(id="page_count", statement="Return how many pages are needed to show `total` items at `per_page` items a page. The last page may be part full. No items need no pages.",
         head="fn page_count(total: u32, per_page: u32) -> u32\n    requires { 0 < per_page }",
         reference="    if total == 0 { 0 } else { (total - 1) / per_page + 1 }",
         wrong="    (total + per_page - 1) / per_page",
         parse="u64", call="page_count(n[0] as u32, n[1] as u32)", sample="page_count(21, 10)",
         oracle=lambda n: -(-n[0] // n[1]),
         cases=[[U32, 2], [U32, U32], [U32 - 1, 10], [1, U32], [0, 5], [21, 10], [20, 10], [1, 1], [U32, 1]]),
    dict(id="progress", statement="Return how far along a job is, as a whole percentage rounded down: done × 100 / total. If total is 0 return 0. If done is more than total return 100.",
         head="fn progress(done: u64, total: u64) -> u8\n    ensures { result ≤ 100 }",
         reference="    if total == 0 { 0 } else if done >= total { 100 } else { ((done as u128 * 100) / (total as u128)) as u8 }",
         wrong="    if total == 0 { 0 } else if done >= total { 100 } else { (done * 100 / total) as u8 }",
         parse="u64", call="progress(n[0], n[1])", sample="progress(1, 4)",
         oracle=lambda n: 0 if n[1] == 0 else min(100, n[0] * 100 // n[1]),
         cases=[[2**63, U64], [U64 - 1, U64], [U64 // 50, U64], [5, 0], [9, 3], [1, 4], [0, 9], [7, 7], [1, 3]]),
    dict(id="next_slot", statement="The slots of a ring are numbered 0 to len - 1. `i` may be any number: it stands for slot i % len. Return the slot after it, which after the last slot is slot 0. If len is 0 return 0.",
         head="fn next_slot(i: usize, len: usize) -> usize\n    ensures { 0 < len → result < len }\n    ensures { len ≡ 0 → result ≡ 0 }",
         reference="    if len == 0 { 0 } else { let j = i % len; if j == len - 1 { 0 } else { j + 1 } }",
         wrong="    if len == 0 { 0 } else { (i + 1) % len }",
         parse="u64", call="next_slot(n[0] as usize, n[1] as usize)", sample="next_slot(6, 7)",
         oracle=lambda n: 0 if n[1] == 0 else (n[0] % n[1] + 1) % n[1],
         cases=[[USIZE, 7], [USIZE, USIZE], [USIZE, 1], [6, 7], [3, 7], [9, 0], [0, 1], [15, 7]]),
    dict(id="remaining", statement="A store holds `capacity` units, of which `used` are taken and `reserved` are promised. Return how many are free: capacity - used - reserved, or 0 if used and reserved together are more than capacity.",
         head="fn remaining(capacity: u32, used: u32, reserved: u32) -> u32\n    ensures { used + reserved ≤ capacity → result + used + reserved ≡ capacity }\n    ensures { capacity < used + reserved → result ≡ 0 }",
         reference="    if used > capacity { 0 } else if reserved > capacity - used { 0 } else { capacity - used - reserved }",
         wrong="    if used + reserved > capacity { 0 } else { capacity - used - reserved }",
         parse="u64", call="remaining(n[0] as u32, n[1] as u32, n[2] as u32)", sample="remaining(10, 3, 4)",
         oracle=lambda n: max(0, n[0] - n[1] - n[2]),
         cases=[[10, U32, 1], [U32, U32, U32], [10, 3, 4], [10, 6, 6], [10, 11, 0], [0, 0, 0], [U32, 1, 2], [10, 5, 5]]),
    dict(id="is_close", statement="Return true if a and b differ by at most `tol`, false otherwise.",
         head="fn is_close(a: i32, b: i32, tol: u32) -> bool",
         reference="    let d: i64 = if a > b { a as i64 - b as i64 } else { b as i64 - a as i64 };\n    d <= tol as i64",
         wrong="    (a - b).abs() as u32 <= tol",
         parse="i64", call="is_close(n[0] as i32, n[1] as i32, n[2] as u32)", sample="is_close(3, 7, 4)",
         oracle=lambda n: yes(abs(n[0] - n[1]) <= n[2]),
         cases=[[I32MAX, I32MIN, 5], [I32MIN, I32MAX, U32], [I32MIN, 0, I32MAX], [I32MIN, 1, U32], [3, 7, 4], [3, 7, 3], [-5, 5, 10], [0, 0, 0], [I32MAX, -1, I32MAX]]),
    dict(id="can_withdraw", statement="An account holds `balance`. Return true if taking out `amount` plus `fee` would still leave at least `floor` in it, false otherwise.",
         head="fn can_withdraw(balance: u64, amount: u64, fee: u64, floor: u64) -> bool",
         reference="    amount <= balance && fee <= balance - amount && floor <= balance - amount - fee",
         wrong="    balance >= amount + fee + floor",
         parse="u64", call="can_withdraw(n[0], n[1], n[2], n[3])", sample="can_withdraw(100, 40, 5, 50)",
         oracle=lambda n: yes(n[0] >= n[1] + n[2] + n[3]),
         cases=[[100, U64, 1, 0], [100, 1, U64, 0], [100, 1, 1, U64], [U64, U64, 0, 0], [100, 40, 5, 55], [100, 40, 5, 56], [0, 0, 0, 0], [5, 6, 0, 0], [U64, 2**63, 2**63, 0]]),
    dict(id="page_end", statement="Items are numbered from 0 and shown `per_page` to a page; pages are numbered from 0. Return the number of the item just past the end of page `page`, which is (page + 1) × per_page, but never more than `total`, the number of items there are.",
         head="fn page_end(page: u32, per_page: u32, total: u32) -> u32\n    ensures { result ≤ total }",
         reference="    let end = (page as u64 + 1) * (per_page as u64);\n    if end > total as u64 { total } else { end as u32 }",
         wrong="    let end = (page + 1) * per_page;\n    if end > total { total } else { end }",
         parse="u64", call="page_end(n[0] as u32, n[1] as u32, n[2] as u32)", sample="page_end(1, 10, 25)",
         oracle=lambda n: min((n[0] + 1) * n[1], n[2]),
         cases=[[U32, 10, 25], [70000, 70000, 25], [65535, 65536, U32], [1, 10, 25], [2, 10, 25], [0, 0, 9], [0, 10, 0], [3, 10, 25]]),
    dict(id="avg3", statement="Return the average of a, b and c, rounded down.",
         head="fn avg3(a: u32, b: u32, c: u32) -> u32\n    ensures { result ≡ (a + b + c) / 3 }",
         reference="    ((a as u64 + b as u64 + c as u64) / 3) as u32",
         wrong="    (a + b + c) / 3",
         parse="u64", call="avg3(n[0] as u32, n[1] as u32, n[2] as u32)", sample="avg3(1, 2, 6)",
         oracle=lambda n: sum(n) // 3,
         cases=[[U32, U32, U32], [U32, 1, 0], [2**31, 2**31, 5], [1, 2, 6], [0, 0, 0], [1, 1, 0], [U32, U32, 0]]),
    dict(id="avg_signed", statement="Return the average of a and b, rounded toward zero.",
         head="fn avg_signed(a: i32, b: i32) -> i32",
         reference="    ((a as i64 + b as i64) / 2) as i32",
         wrong="    (a + b) / 2",
         parse="i64", call="avg_signed(n[0] as i32, n[1] as i32)", sample="avg_signed(3, 8)",
         oracle=lambda n: trunc_div(n[0] + n[1], 2),
         cases=[[I32MAX, I32MAX], [I32MIN, I32MIN], [I32MAX, 1], [I32MIN, -1], [I32MIN, I32MAX], [-3, -4], [3, 8], [-7, 2], [0, 0]]),
    dict(id="scale", statement="Return value × num / den, rounded down. If den is 0 return 0. If the answer is too large for a u32 return u32::MAX.",
         head="fn scale(value: u32, num: u32, den: u32) -> u32\n    ensures { den ≡ 0 → result ≡ 0 }",
         reference="    if den == 0 { 0 } else { let r = (value as u64 * num as u64) / (den as u64); if r > u32::MAX as u64 { u32::MAX } else { r as u32 } }",
         wrong="    if den == 0 { 0 } else { value * num / den }",
         parse="u64", call="scale(n[0] as u32, n[1] as u32, n[2] as u32)", sample="scale(10, 3, 4)",
         oracle=lambda n: 0 if n[2] == 0 else min(U32, n[0] * n[1] // n[2]),
         cases=[[U32, U32, U32], [U32, 2, 1], [70000, 70000, 70000], [U32, U32, 1], [10, 3, 4], [10, 3, 0], [0, 9, 9], [7, 1, 7]]),
    dict(id="in_range", statement="A buffer holds `total` bytes. Return true if the `len` bytes starting at byte `start` all lie inside it, false otherwise. A range of no bytes lies inside if `start` is at most `total`.",
         head="fn in_range(start: usize, len: usize, total: usize) -> bool",
         reference="    start <= total && len <= total - start",
         wrong="    start + len <= total",
         parse="u64", call="in_range(n[0] as usize, n[1] as usize, n[2] as usize)", sample="in_range(2, 3, 5)",
         oracle=lambda n: yes(n[0] + n[1] <= n[2]),
         cases=[[USIZE, 1, 10], [1, USIZE, 10], [USIZE, USIZE, USIZE], [2, 3, 5], [2, 4, 5], [5, 0, 5], [6, 0, 5], [0, 0, 0]]),
    dict(id="fee", statement="Return the fee on `amount` at `bps` basis points, rounded down: amount × bps / 10000. A bps above 10000 counts as 10000.",
         head="fn fee(amount: u64, bps: u16) -> u64",
         reference="    let b = if bps > 10000 { 10000u128 } else { bps as u128 };\n    let f = (amount as u128 * b) / 10000;\n    if f > amount as u128 { amount } else { f as u64 }",
         wrong="    let b = if bps > 10000 { 10000 } else { bps as u64 };\n    amount * b / 10000",
         parse="u64", call="fee(n[0], n[1] as u16)", sample="fee(20000, 25)",
         oracle=lambda n: n[0] * min(n[1], 10000) // 10000,
         cases=[[U64, 10000], [U64, 1], [2**60, 250], [U64, 65535], [20000, 25], [9999, 1], [0, 500], [100, 20000]]),
]
SETS = {"easy": TASKS, "hard": HARD}
BY_ID = {task["id"]: task for group in SETS.values() for task in group}

MAIN_TEST = """
fn main() {{
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let n: Vec<{parse}> = line.split_whitespace().map(|s| s.parse().unwrap()).collect();
    println!("{{}}", {call});
}}
"""
MAIN_SAMPLE = """
fn main() {{
    println!("{{}}", {sample});
}}
"""


def function(task, body):
    return "#[total]\n%s\n{\n%s\n}\n" % (task["head"], body.rstrip("\n"))


def program(task, body, hidden=False):
    """The whole file: the function with this body, and a main. `hidden` gives the main that reads one test's numbers."""
    main = MAIN_TEST.format(parse=task["parse"], call=task["call"]) if hidden else MAIN_SAMPLE.format(sample=task["sample"])
    return "#![dialect(Rust)]\n\n" + function(task, body) + main


def judge(task, body, ask):
    """Runs the hidden inputs, one a run so that a panic spoils only its own. Returns [(numbers, expected, got or why not)]."""
    results = []
    for numbers in task["cases"]:
        answer = ask(program(task, body, hidden=True), "fast", stdin=" ".join(map(str, numbers)) + "\n")
        expected = str(task["oracle"](numbers))
        if answer.get("stage") == "run" and answer.get("ok"):
            got = answer.get("stdout", "").strip()
        elif answer.get("stage") == "run":
            got = "PANIC" if "panicked" in answer.get("stderr", "") else "CRASH"
        else:
            got = "NO BUILD"
        results.append((numbers, expected, got))
    return results
