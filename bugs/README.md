# Famous bugs, modelled in a few lines

Each folder holds `bug.rt`, a few lines that make the same mistake, and `fix.rt`. The buggy version builds and runs
without proofs and is refused by the prover; the fix proves. These are models of the mistake, not the original code,
which was Java, C, C++ and Ada. Results are in [FINDINGS.md](../FINDINGS.md), section 2.

| Folder | What happened | Checked against |
|---|---|---|
| `binary-search` | Joshua Bloch's post of 2 June 2006: `int mid = (low + high) / 2` overflows for large arrays, in `java.util` and in most textbook binary searches. His fix: `low + ((high - low) / 2)`. | [Google Research blog](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/) |
| `heartbleed` | CVE-2014-0160, public 7 April 2014. OpenSSL's heartbeat reply copied as many bytes as the request's length field claimed, without comparing it to the record's real size, so up to 64 KB of neighbouring memory leaked. The fix discards a request whose claimed length does not fit. | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2014-0160), [OWASP](https://owasp.org/www-community/vulnerabilities/Heartbleed_Bug) |
| `bitcoin-overflow` | CVE-2010-5139, August 2010. An integer overflow in bitcoind before 0.3.11 let a crafted transaction create coins; about 184 billion BTC were made and the chain was rolled back. | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2010-5139), [Ubuntu](https://ubuntu.com/security/CVE-2010-5139). The 184 billion figure rests on one secondary source, and the exact arithmetic that overflowed was not confirmed: our model, a sum of two outputs, is the usual account. |
| `boeing-787` | FAA AD 2015-09-07, issued 23 April 2015. A counter in the generator control units overflows after 248 days of continuous power and the units go into failsafe; if all four started together, all AC power is lost. Interim fix: switch the power off and on within 248 days. | [Federal Register](https://www.federalregister.gov/documents/2015/05/01/2015-10066/airworthiness-directives-the-boeing-company-airplanes). The FAA text does not give the counter's width or unit; "a signed 32-bit count of hundredths of a second" is the common inference from 248 days, not a stated fact. |
| `ariane-5` | Flight 501, 4 June 1996. A 64-bit floating point value, the horizontal bias, was converted to a 16-bit signed integer it did not fit, raising an operand error that was not handled. The inquiry board found the conversion had been left unprotected on the reasoning that the value could not get that large, which was true of Ariane 4's trajectory. | [Inquiry board report, 19 July 1996](https://www.esa.int/Newsroom/Press_Releases/Ariane_501_-_Presentation_of_Inquiry_Board_report) |
| (not yet here) Zune | 31 December 2008. A date routine in a clock driver looped forever on day 366 of a leap year, freezing 30 GB Zunes until the next day. | [Princeton CITP](https://blog.citp.princeton.edu/2009/01/12/debugging-zune-blackout/) |

`log4shell/` is different in kind: see FINDINGS.md, section 3.
