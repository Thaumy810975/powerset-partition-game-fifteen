# The fifteen-point case and a sparse range for Wiesner's powerset partition game

[中文证明](中文证明.md) · [English proof (PDF)](proof.pdf) · [LaTeX source](proof.tex) · [Fifteen-point verifier](verify_fifteen.py) · [Certificate](certificate.txt) · [Finite-game checks](verify.py)

## Problem Statement

Partition the nonempty subsets of an $n$-point set into $m$ nonempty blocks. Choose the first point freely. A block is active if a member meets the chosen set. A later move selects a point from a member of an active block that avoids all chosen points. Wiesner asks whether some terminal play activates at least $\lceil m/2\rceil$ blocks. [MathOverflow 455120](https://mathoverflow.net/questions/455120)

## Main Result

The conjecture holds on fifteen points for every block count. Combined with the earlier result, this covers all ground sets of size one through fifteen. The exact certificate checks 960 types of three-terminal covers, with 49,585 profile/block-count pairs passing the capacity screen. [Fourteen-point proof and certificate](https://github.com/Thaumy810975/powerset-partition-game-fourteen/tree/36358632c6afc05950164a4bfaecbc353f1fc104)

If $m^4\le 2^{n+1}$, the desired terminal play exists. For $n=40$, this covers every partition into at most $1,217$ blocks.

Let $q$ be the minimum number of reachable terminal sets covering the ground set. When $q\le2$ the conclusion holds without a block-count restriction. When $q\ge3$, put $M=(q+1)2^{n-q}$. The proof also gives the sufficient condition $\log_2 m\le n/2-M\log_2(M)/2^{n+1}$.

## How to Verify

Run `python3 verify_fifteen.py` to reproduce the fifteen-point certificate and compare with `certificate.txt`. Run `python3 verify.py` with Python 3.10 or later. The script checks 883 exhaustive partitions on one to three points, 195 further partitions generated with a fixed seed, and 21 constructed partitions with known terminal cover sizes. It uses exact integers. The final line is `All checks passed.` Build the English PDF with `tectonic proof.tex`.

## Proof Overview

Concavity of the logarithm gives a strict lower bound on the number of subsets available for moves. Shattering bounds this count by the sum of sizes in the downward closure of the reachable prefixes. In a counterexample that family contains at most one member of each complementary pair, which bounds its size and therefore the sum. The covering theorem of Brace and Daykin yields the condition involving $q$ and excludes four or more covering terminals on fifteen points in the remaining range. For three covering terminals, Erdős–Ko–Rado bounds the reachable residual sets. The verifier combines that upper bound with exact counts of possible move witnesses and Harris’s inequality. [Brace and Daykin](https://doi.org/10.1017/S0004972700047067) · [Erdős, Ko and Rado](https://doi.org/10.1093/qmath/12.1.313) · [Harris](https://doi.org/10.1017/S0305004100034241)

## AI Assistance Disclosure

Zhang Weizhi (Capital Medical University) directed the investigation. OpenAI Codex developed the proof, wrote and ran the verifier, and drafted the materials. The derivation and the Python checks are available for independent reproduction. Independent human review has not been recorded.

The code is under the [MIT License](LICENSE). The notes and PDF are under [CC BY 4.0](LICENSE-CC-BY-4.0.txt).
