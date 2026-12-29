# Raw runs

## 2026-12-29, fresh boot (the numbers in the main README)

"This build" is everything with patch 0002 off.

| Prompts | Engine | tok/s | Drafts accepted | Tokens/step | ms/step | First token, ms | Reading, tok/s | Experts in VRAM | Tokens/reply | Replies |
|---|---|---|---|---|---|---|---|---|---|---|
| 35 short prompts | official | 103 | 72% | 3.52 | 34.0 | 763 | 171 | 86% | 270 | 36 |
| 35 short prompts | this build | 126 | 74% | 3.77 | 30.0 | 758 | 176 | 86% | 226 | 35 |
| 4K prompts | official | 82 | 63% | 2.40 | 29.2 | 3283 | 1215 | 87% | 830 | 3 |
| 4K prompts | this build | 92 | 63% | 2.41 | 26.2 | 3248 | 1228 | 88% | 808 | 3 |
| 32K prompt | official | 79 | 65% | 2.40 | 30.3 | 20192 | 1613 | 86% | 1229 | 1 |
| 32K prompt | this build | 91 | 65% | 2.40 | 26.5 | 20081 | 1622 | 87% | 1384 | 1 |

Reading the same 32,577-token prompt, a new engine start each time:

```
18:32:02 round 1 this build: read in 19864 ms (1640.0 tok/s)
18:32:49 round 1 official: read in 20151 ms (1616.6 tok/s)
18:33:34 round 1 this build: read in 19949 ms (1633.0 tok/s)
18:34:19 round 2 this build: read in 20005 ms (1628.5 tok/s)
18:35:07 round 2 official: read in 20116 ms (1619.4 tok/s)
18:35:52 round 2 this build: read in 19906 ms (1636.6 tok/s)
18:36:38 round 3 this build: read in 19966 ms (1631.6 tok/s)
18:37:25 round 3 official: read in 20359 ms (1600.1 tok/s)
18:38:10 round 3 this build: read in 19976 ms (1630.8 tok/s)
18:38:55 round 4 this build: read in 19817 ms (1643.9 tok/s)
18:39:41 round 4 official: read in 20044 ms (1625.3 tok/s)
18:40:25 round 4 this build: read in 19568 ms (1664.8 tok/s)
```

## Quality, question by question

[`quality.csv`](quality.csv): 1 = solved, 0 = not solved. MATH uses the rescored result.

# Earlier series

In these runs `e3` and `e3h` had patch 0002 switched on.

`now` = official engine 0.1.94, `e1` = v0.2.44 + #11554 + #11965, `e1s` = e1 + patch 0003 + streaming loads, `e1b` = e1s + background swaps (`e1bno`: switched off), `g21` = #11973 + #11554 with patch 0002 only, `e3` = everything with the embedding in VRAM, `e3h` = everything.

hit = share of expert lookups found in VRAM; accept = accepted drafts; slots = experts in VRAM.

## First three rounds

```
now       ALL 77.9 tok/s | code 94 chat 65 edit 77 godot 81 | read 1318 | hit 82.3% | accept 0.60 | 3155 slots
e1        ALL 77.5 tok/s | code 87 chat 64 edit 80 godot 84 | read 1326 | hit 83.6% | accept 0.58 | 3156 slots
e1s       ALL 81.1 tok/s | code 93 chat 67 edit 80 godot 89 | read 1321 | hit 82.5% | accept 0.58 | 3152 slots
e1        ALL 75.1 tok/s | code 81 chat 62 edit 73 godot 89 | read 1337 | hit 81.5% | accept 0.57 | 3153 slots
e1s       ALL 82.9 tok/s | code 96 chat 66 edit 82 godot 95 | read 1328 | hit 82.8% | accept 0.57 | 3153 slots
now       ALL 75.4 tok/s | code 78 chat 65 edit 79 godot 82 | read 1328 | hit 84.4% | accept 0.55 | 3153 slots
e1s       ALL 80.2 tok/s | code 81 chat 67 edit 85 godot 92 | read 1315 | hit 82.9% | accept 0.56 | 3153 slots
now       ALL 76.8 tok/s | code 80 chat 64 edit 78 godot 90 | read 1318 | hit 83.3% | accept 0.58 | 3155 slots
e1        ALL 78.2 tok/s | code 89 chat 66 edit 80 godot 81 | read 1355 | hit 84.0% | accept 0.58 | 3155 slots
```

## Final three rounds

```
now       ALL 75.9 tok/s | code 86 chat 64 edit 76 godot 81 | read 1316 | hit 81.9% | accept 0.56 | 3140 slots
e3        ALL 90.1 tok/s | code 103 chat 75 edit 87 godot 102 | read 1302 | hit 82.8% | accept 0.57 | 3144 slots
e3h       ALL 93.7 tok/s | code 94 chat 82 edit 96 godot 106 | read 1341 | hit 84.5% | accept 0.58 | 3282 slots
e3        ALL 90.5 tok/s | code 97 chat 74 edit 94 godot 102 | read 1323 | hit 82.5% | accept 0.56 | 3143 slots
e3h       ALL 93.4 tok/s | code 102 chat 76 edit 94 godot 108 | read 1361 | hit 83.4% | accept 0.57 | 3282 slots
now       ALL 77.7 tok/s | code 92 chat 64 edit 74 godot 88 | read 1341 | hit 82.3% | accept 0.60 | 3142 slots
e3h       ALL 93.5 tok/s | code 110 chat 74 edit 91 godot 108 | read 1371 | hit 82.7% | accept 0.59 | 3282 slots
now       ALL 75.9 tok/s | code 79 chat 64 edit 79 godot 85 | read 1354 | hit 82.5% | accept 0.58 | 3144 slots
e3        ALL 90.6 tok/s | code 104 chat 72 edit 94 godot 100 | read 1342 | hit 82.8% | accept 0.57 | 3144 slots
```

## Background swaps, one run each (bge2, bge2s192, bgs48: other swap rates)

```
e1b       ALL 87.2 tok/s | code 101 chat 70 edit 86 godot 101 | read 1313 | hit 81.7% | accept 0.61 | 3153 slots
e1bno     ALL 82.0 tok/s | code 96 chat 68 edit 78 godot 93 | read 1325 | hit 83.2% | accept 0.56 | 3153 slots
bge2      ALL 85.1 tok/s | code 105 chat 69 edit 83 godot 92 | read 1316 | hit 85.8% | accept 0.59 | 3153 slots
bge2s192  ALL 84.1 tok/s | code 100 chat 70 edit 82 godot 90 | read 1319 | hit 85.3% | accept 0.57 | 3150 slots
bgs48     ALL 85.8 tok/s | code 96 chat 69 edit 87 godot 98 | read 1311 | hit 76.0% | accept 0.59 | 3149 slots
```

## B70 paths on the B580, without patches 0003-0005

```
g21       ALL 58.2 tok/s | chat 58 | read 0 | hit 65.3% | accept 0.71 | 3153 slots
g21       ALL 82.3 tok/s | code 87 chat 67 edit 88 godot 94 | read 1328 | hit 84.5% | accept 0.60 | 3153 slots
```

## CPU kernel alone (patch 0003)

nt = tokens per expert, 1t / 6t = threads.

```
BEFORE
Q4_K/Q6_K nt1  hash e9ea1b3913d0eb9e | cache 1t  23.5 | cache 6t 100.1 | RAM 1t  20.9 | RAM 6t  45.6 GB/s
Q4_K/Q6_K nt2  hash f33dfaa4aba67ebb | cache 1t  13.1 | cache 6t  51.1 | RAM 1t  10.1 | RAM 6t  35.5 GB/s
Q4_K/Q6_K nt3  hash 340b8439738f360f | cache 1t   8.8 | cache 6t  35.7 | RAM 1t   7.4 | RAM 6t  29.0 GB/s
Q4_K/Q6_K nt4  hash c40c4e5472b28529 GB/s
Q4_K/Q6_K nt5  hash e0b4c3d14cd5dc41 GB/s
Q4_K/Q6_K nt7  hash 98b04a371cca8ed5 GB/s
Q5_K/Q5_K nt1  hash 35c44faaca2d0532 | cache 1t  20.8 | cache 6t  87.0 | RAM 1t  18.5 | RAM 6t  45.3 GB/s
Q5_K/Q5_K nt2  hash 22c778ef0cedbfa6 | cache 1t  11.1 | cache 6t  45.8 | RAM 1t  10.2 | RAM 6t  36.3 GB/s
Q5_K/Q5_K nt3  hash 22c10d30432c60d9 | cache 1t   7.5 | cache 6t  28.4 | RAM 1t   6.9 | RAM 6t  27.5 GB/s
Q5_K/Q5_K nt4  hash f503beec57dbed7a GB/s
Q5_K/Q5_K nt5  hash 9fbeeac204b0f569 GB/s
Q5_K/Q5_K nt7  hash bfca6b7cabed0499 GB/s
Q6_K/Q4_K nt1  hash b531c613432db22a GB/s
Q6_K/Q4_K nt2  hash 18bcde43e8cf387b GB/s
Q6_K/Q4_K nt3  hash e6e492a146691d82 GB/s
Q6_K/Q4_K nt4  hash 4f724b05cd893a9f GB/s
Q6_K/Q4_K nt5  hash 948444b85079733b GB/s
Q6_K/Q4_K nt7  hash cb81109325b5ddc2 GB/s
AFTER
Q4_K/Q6_K nt1  hash e9ea1b3913d0eb9e | cache 1t  25.0 | cache 6t  97.6 | RAM 1t  23.7 | RAM 6t  45.8 GB/s
Q4_K/Q6_K nt2  hash f33dfaa4aba67ebb | cache 1t  14.3 | cache 6t  56.2 | RAM 1t  14.7 | RAM 6t  45.5 GB/s
Q4_K/Q6_K nt3  hash 340b8439738f360f | cache 1t  10.5 | cache 6t  40.4 | RAM 1t   9.8 | RAM 6t  40.3 GB/s
Q4_K/Q6_K nt4  hash c40c4e5472b28529 GB/s
Q4_K/Q6_K nt5  hash e0b4c3d14cd5dc41 GB/s
Q4_K/Q6_K nt7  hash 98b04a371cca8ed5 GB/s
Q5_K/Q5_K nt1  hash 35c44faaca2d0532 | cache 1t  21.0 | cache 6t  83.9 | RAM 1t  20.4 | RAM 6t  46.2 GB/s
Q5_K/Q5_K nt2  hash 22c778ef0cedbfa6 | cache 1t  13.5 | cache 6t  51.4 | RAM 1t  12.7 | RAM 6t  44.9 GB/s
Q5_K/Q5_K nt3  hash 22c10d30432c60d9 | cache 1t  10.0 | cache 6t  37.6 | RAM 1t   9.5 | RAM 6t  36.0 GB/s
Q5_K/Q5_K nt4  hash f503beec57dbed7a GB/s
Q5_K/Q5_K nt5  hash 9fbeeac204b0f569 GB/s
Q5_K/Q5_K nt7  hash bfca6b7cabed0499 GB/s
Q6_K/Q4_K nt1  hash b531c613432db22a GB/s
Q6_K/Q4_K nt2  hash 18bcde43e8cf387b GB/s
Q6_K/Q4_K nt3  hash e6e492a146691d82 GB/s
Q6_K/Q4_K nt4  hash 4f724b05cd893a9f GB/s
Q6_K/Q4_K nt5  hash 948444b85079733b GB/s
Q6_K/Q4_K nt7  hash cb81109325b5ddc2 GB/s
```
