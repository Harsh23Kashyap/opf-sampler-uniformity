# Paper selection

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. The first candidate passed, so the second was listed but not checked.

## Candidate 1: Order-Preserving Symmetric Encryption

- Venue and year: EUROCRYPT 2009 (LNCS 5479); full version Cryptology ePrint Archive 2012/624, revision dated November 4, 2012
- Authors: Alexandra Boldyreva (first author; School of Computer Science, Georgia Institute of Technology, per the paper's title page), Nathan Chenette (Clemson; work mostly done at Georgia Tech), Younho Lee (Yeungnam University; work done at Georgia Tech), Adam O'Neill (Boston University; work done at Georgia Tech and UT). Authorship checked on the ePrint entry page and the PDF title page.
- Open-access URL: https://eprint.iacr.org/2012/624 (the ePrint entry page states license CC BY). The PDF was fetched through the Wayback Machine snapshot https://web.archive.org/web/20210506155247/http://eprint.iacr.org/2012/624.pdf because eprint.iacr.org served a bot check (HTTP 403) to both curl and a browser fetch.
- Code: no authors' code. A third-party pip implementation of this exact scheme exists: pyope 0.2.2 (https://github.com/tonyo/pyope, PyPI `pyope`), MIT license, LICENSE file read on raw.githubusercontent.com ("Copyright (c) 2015 Anton Ovchinnikov"). Pure Python, 464 lines, depends on `cryptography` and `six`.
- Data: none needed. Inputs are integers in small domains generated locally.
- Feasibility gate:
  - Authorship: pass (first author, Georgia Tech affiliation on the paper)
  - Access: pass (CC BY ePrint PDF)
  - Artifact: pass (pip package, MIT, no compile step)
  - Data: pass (synthetic integers, no download)
  - Compute fit: pass. Each encryption is at most log N + 1 HMAC plus AES calls. A tiny-domain experiment (M around 4 to 64, N around 8 to 4096, a few thousand keys) runs in minutes on a CPU.
  - Scale: pass. Theorem 3.1 (the big-jump IND-OCPA attack, advantage above 1/(2t) when N < t^floor(M/4)) and Theorem 4.2 (the lazy sampler gives a uniformly random order-preserving function) are statements about small M and N, so the effect shows at laptop scale.
  - Result type: attack success rate, a correctness count, and a recursion count (Proposition 4.3). No wall-clock claim.
  - Ethics: pass. Only a local library on synthetic integers; no live system, no scanning, no personal data.
- Substance scores: scientific value 26/30 (the paper states it is the first provable-security study of OPE), centrality 24/25 (her best-known line of work), headroom 15/20 (pyope's code differs from the paper's Figure 2 in what TapeGen is keyed on and in the HG equals 0 branch, so a fidelity check has a real question to answer), scale invariance 13/15 (the theorems are stated for any M and N), application and fit 8/10 (fits MS Cybersecurity). Total 86/100.

## Candidate 2: Order-Preserving Encryption Revisited: Improved Security Analysis and Alternative Solutions

- Venue and year: CRYPTO 2011. Authors recalled from memory, not checked against a source: Boldyreva, Chenette, O'Neill.
- Not checked: authorship, open-access copy, code and license were not verified, because candidate 1 passed the gate first. No scores are given.

## Chosen paper

Chosen paper: Order-Preserving Symmetric Encryption (Boldyreva, Chenette, Lee, O'Neill; EUROCRYPT 2009, ePrint 2012/624). It passed every gate item first, ships as an MIT pip package, and its main results are an attack-success bound and a correctness statement that both show at small M and N. The planned reproduction target: run the Theorem 3.1 big-jump adversary against pyope and compare the measured advantage with the 1/(2t) bound, and test the Theorem 4.2 uniformity claim by enumerating keys at tiny M and N.
