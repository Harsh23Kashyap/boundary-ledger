# Boundary Ledger

A record-type boundary review based on *Abstracting Gradual Typing Moving Forward*. Inspect the source's published width-hiding example, compare both cast groupings, and review exact endpoint/path witnesses.

[Interactive review](https://harsh23kashyap.github.io/boundary-ledger/) · [Protocol](PROTOCOL.md) · [Findings](FINDINGS.md)

## Result

The frozen grid contains 104,976 four-descriptor chains; 10,640 pass adjacent checks. Original gradual-row evidence has 240 grouping disagreements. BRR agrees with the exact finite relation on every checked chain, without grouping disagreements. This reproduces the paper's known distinction; it is not a new theorem or an improvement over the exact conventional control. All cases, including failures, are saved.

The additional contribution is an inspectable boundary-review application: edit four descriptors, inspect a pair or complete path, filter and paginate all cases, save notes locally and export a source-bound review. The browser verifies its complete 5.1 MB census projection before enabling controls. The interface does not sanitize production data.

## Reproduce

Python 3.12 or newer; standard library only. No model downloads, private data or GPU needed.

```sh
python3 scripts/check_site.py
python3 scripts/check.py analysis/first
python3 scripts/check_release.py
python3 scripts/build_site.py
python3 -m http.server --directory _site 8000
```

The release check generates a complete fresh census in analysis/fresh, checks it independently and requires exact byte equality with the saved files. Use a fresh checkout or move that generated directory aside before repeating this command. Original outputs and 11 scientific seals must remain unchanged. The independent checker imports neither model nor collector functions.

## Source and limits

Felipe Bañados Schwerter, Alison M. Clark, Khurram A. Jafery and Ronald Garcia, *Abstracting Gradual Typing Moving Forward: Precise and Space-Efficient*, arXiv 2010.14094v2, accepted to POPL 2021. [Technical report](https://arxiv.org/abs/2010.14094v2), [2018 AGT erratum](https://www.cs.ubc.ca/~rxg/agt-erratum.pdf), [author artifact](https://github.com/Coquihalla/agt-moving-forward).

The report's 52 pages, appendices and 22 rule figures were inspected; Figure 22 rightmost visual columns exceed its page raster, so extracted equations were also read. The corrected outer initial-evidence normalization is retained. The original Racket/Coq artifact 6c9eff05c576fbc2595c141d68481c6f4f745d02 was not run or redistributed; no license was identified. This repository contains independently written diagnostic code and authored data, not author source or the paper PDF.

The model covers flat Int/Bool records over x,y with z as an extra-field sentinel. It omits nested records, functions, recursion, arbitrary label sets and full interpreter behaviour. Integer representation counts use different units and do not measure bytes, stack/heap efficiency or speed. No mechanical proof reproduction is claimed. Read UI_QA.md for native checks and remaining manual accessibility/performance gaps.
