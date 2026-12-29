# Qwen4-35B-A3B on a 12 GB Intel Arc B580: 103 → 126 tok/s

**What we did: we customized the [Strata](https://github.com/Niko1221/Strata) engine for Qwen4 on Intel Arc.**

Qwen4-35B-A3B does not fit in 12 GB: only about a third of its experts stay on the card, and the CPU computes the rest. We found where the engine was waiting in that setup and changed those parts:

- how the CPU picks up the GPU's results,
- how experts move to the card while the model is writing,
- what is kept in VRAM, so that more experts fit,
- the CPU code for Qwen4's Q4 / Q5 / Q6 experts.

On top of that we combined open Strata pull requests by other authors, listed in [Credits](#credits). The model itself is not changed.

**Result:**

- **Short prompts: 103 → 126 tok/s.** 4K prompts: 82 → 92. 32K prompts: 79 → 91.
- **Same quality in our tests:** 933 of 1,001 benchmark questions solved, 931 with the official engine.
- **Same model file.** No smaller quantisation, no removed experts.

This is an unofficial, experimental patch set. It is not affiliated with Strata or Intel.

> **Made mostly with AI.** Claude (Anthropic) did most of this work: it profiled the engine, wrote patches 0002-0005, the scripts and this README, and ran the benchmarks. survivor-os set the goals, made the decisions, questioned the results and provided the PC everything was measured on. Read the patches before you rely on them.

## Features

**New here** (a search of the Strata issues and pull requests on 2026-12-29 found no equivalent for this engine; tell us if we missed yours):

- **Fast activation reads.** The CPU no longer reads GPU-written memory past its cache. Preparation takes 0.13 ms per step instead of 2.4.
- **Expert swaps in the background.** The engine no longer stops for about 15 ms every fourth step to copy experts to the card.
- **More experts on the card.** The word table moves to RAM, which makes room for 142 more experts in 12 GB.
- **An extra timing line** in Strata's own step breakdown that shows the pauses between steps.

**From others, combined and tested together:** #11973 and #11965 by xiangyuT, #11554 by xuzhunzhi. These are open pull requests, not part of a Strata release yet.

**Who it is for:** a 12 GB Battlemage card with a model that does not fit in VRAM. If your model fits completely, the first three items do little, and plain #11973 is the better choice.

**What you keep:** the same model file, the same quantisation, 128K context, pictures and DFlash 2. No weights are changed and no experts are replaced by cheaper ones.

## Result

Decode speed, 2026-12-29. Same prompts, greedy, thinking low, one pass per engine:

| Prompts | Official 0.1.94 | This build | Tokens/s | Time per step |
|---|---|---|---|---|
| 35 short ones (code, maths, chemistry) | 103 tok/s | **126 tok/s** | +22% | 34.0 → 30.0 ms |
| 3 of about 4K tokens (explain C++ code) | 82 tok/s | **92 tok/s** | +12% | 29.2 → 26.2 ms |
| 1 of 32,577 tokens (explain C++ code) | 79 tok/s | **91 tok/s** | +15% | 30.3 → 26.5 ms |

**Time per step is the fairer number.** Tokens per second also depend on how many drafts are accepted, and on the short prompts this build was a little luckier (74% against 72%). It is one pass on one PC, so expect a few percent of noise.

**Not faster:** prompt reading (1622 against 1613 tok/s at 32K) and the time to the first token (0.76 s on short prompts, 20 s at 32K) are the same.

An earlier series with other prompts and patch 0002 switched on gave 76.5 → 91.7 tok/s. The raw runs are in [`results/`](results).

The comparison is against the released binary, so it also contains the difference between engine 0.1.94 and the v0.2.44 source. That part is small: v0.2.44 with #11554 alone measured 76.9 against 76.7.

## Quality

Both engines answered the same 1,001 benchmark questions once, greedy, thinking low:

| Benchmark | Official 0.1.94 | This build |
|---|---|---|
| HumanEval+ (code) | 145 / 164 | 145 / 164 |
| MMLU college mathematics + abstract algebra | 194 / 200 | 190 / 200 |
| MMLU high school + college chemistry | 271 / 303 | 269 / 303 |
| GSM8K, first 200 | 197 / 200 | 197 / 200 |
| MATH-500, level 5 | 124 / 134 | 132 / 134 |
| **Total** | **931 (93.0%)** | **933 (93.2%)** |

Only the official engine solved 13 of them, only this build solved 15. That is what chance looks like: we see no loss, and we do not claim a gain.

- MATH answers were rescored for both engines by the same rules, so that equal answers written differently ("-2, 1" and "1, -2") both count.
- The MMLU college chemistry key has known errors. We kept the official key for both engines.
- On 14 harder coding tasks of our own, 10 tries each, the official engine solved 101 of 140 and this build 95. The difference is within chance (p = 0.51).
- On 5,507 fixed tokens the two engines differ (KL 0.0073) about as much as the official engine differs from itself between runs (0.0070).

**Setup:** Arc B580 12 GB, Core i5-12400 (AVX-VNNI, no AVX-512), 32 GB DDR4-3200, Windows 11. Qwen4-35B-A3B UD-Q4_K_XL GGUF (an abliterated fine-tune by a third party, so the scores are not those of the original model), DFlash 2 drafter (`--spec 6`), 128K context, int8 KV, 512 MiB VRAM reserve.

## What the patches do

| Patch | Change | Measured effect |
|---|---|---|
| 0001 | [#11554](https://github.com/Niko1221/Strata/pull/11554) by **xuzhunzhi**, cherry-picked: fused Battlemage paths with a partial expert cache | No gain alone on this PC (76.9 vs 76.7) |
| 0002 | `STRATA_KQP_B70_FORCE_G21=1` lets the B580 take the paths that [#11973](https://github.com/Niko1221/Strata/pull/11973) limits to the 32 GB Arc Pro B70. Off by default | Not measured on its own yet |
| 0003 | AVX-VNNI rows for Q4_K / Q5_K / Q6_K experts | Same bits. +24-39% for 2-3 tokens in isolation, **about nothing end to end**: the CPU part is limited by RAM bandwidth |
| 0004 | The CPU reads the GPU's activations once with streaming loads | Preparation 2.4 → 0.13 ms per step |
| 0004 | Adaptive expert swaps run beside the next steps | Pauses 470 → 138 ms per 450-token reply |
| 0005 | `STRATA_EMBED_HOST=1` keeps the embedding table in RAM | 142 more experts in VRAM, 90.4 → 93.5 tok/s (measured with 0002 on) |

The base is the head of [#11973](https://github.com/Niko1221/Strata/pull/11973) by **xiangyuT**, which includes the rounding fix [#11965](https://github.com/Niko1221/Strata/pull/11965).

### Why it was slow

- **Activations.** The GPU writes them into mapped host memory. Ordinary loads from it were about 18 times slower than one streaming copy, and the quantiser read its input up to three times.
- **Expert swaps.** Every fourth step the engine copies up to 96 experts of about 2 MB to the GPU. The RAM copy is not page-locked here, so the copies block, and the decode loop waited about 15 ms. Now the evicted experts are marked first, that table is uploaded to the GPU, and the copies run on their own thread.

## Checks

- Kernel 0003: identical output checksums against the previous code for three format pairs and 1, 2, 3, 4, 5 and 7 tokens.
- 30 questions with known answers at temperature 0: 30 of 30, the same as the official engine (`bench/quality.py`).
- 84K-token prompt: a hidden code was found, the follow-up turn worked, and so did image input.
- 32K-token prompt: 8 of 8 runs in a row finished.

**Not checked:** the official parity suite, long agent sessions, prompts over 84K tokens, Linux, other Arc cards, other models, more than one GPU, `--batch`.

## Limits

- **Many long runs in a row can stall.** After hours of long prompts and forced stops, reading a prompt sometimes hung or became several times slower, with the official engine slowed down too. The graphics driver is the likely cause, not proven. Rebooting the PC fixed it, and the numbers above are from a fresh boot.

- The B70 paths are **not validated on the B580 by their author**. Patch 0002 is off by default for that reason.
- The background swaps assume the experts are fully loaded in RAM (the default "expert arena"). Set `STRATA_ADAPT_BG=0` if you stream experts from disk.
- Replies are not reproducible word for word while adaptive swaps are on, even at temperature 0: an expert may run on the GPU or on the CPU depending on when its copy lands, and the two round differently. Strata has this without our patches too ([#12133](https://github.com/Niko1221/Strata/issues/12133)); background copies make it more timing-dependent. Use `--adapt-every 0` if you need repeatable output.
- Do not lower the VRAM reserve to 256 MiB to fit more experts. It was slower here (89.8 tok/s in one run) and the engine warned that requests may stall.

## Build (Windows)

You need Visual Studio Build Tools (C++), CMake, Ninja, Intel oneAPI DPC++ 2026.3, the [OpenCL headers](https://github.com/KhronosGroup/OpenCL-Headers), a [sycl-tla](https://github.com/intel/sycl-tla) checkout (tested at `5ba35be`) and `ocloc`.

```sh
git clone https://github.com/Niko1221/Strata.git
cd Strata
git fetch origin pull/11973/head
git checkout 3d2fbeafaff19f7dcd72cb21cc44d1797aee8d69
git am /path/to/this/repo/patches/*.patch
```

Then build with the script. It only loads the Visual Studio environment and runs two CMake commands (`--dry-run` prints them without running anything):

```sh
python build.py --src Strata --out build --oneapi C:\path\to\oneapi --opencl-headers C:\path\to\OpenCL-Headers --tla C:\path\to\sycl-tla
```

Or by hand, in an "x64 Native Tools" prompt with the oneAPI `Library\bin`, `bin`, `Library\lib` and `Library\include` folders and the OpenCL headers added to `PATH`, `LIB` and `INCLUDE`:

```sh
cmake -G Ninja -S Strata/engine/sycl -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=icx -DCMAKE_CXX_COMPILER=icx -DSTRATA_SYCL_PARITY=OFF -DSTRATA_SYCL_AOT=bmg-g21 -DSTRATA_GEOMETRY=q4_lite -DSTRATA_SYCL_TLA_DIR=C:/path/to/sycl-tla -DSTRATA_SYCL_TLA_ATTN=OFF
cmake --build build --target strata -- -j 4
```

`STRATA_SYCL_TLA_ATTN` is off because it did not compile with this toolchain. The last step, compiling for the GPU, took about five minutes on six cores.

Put the oneAPI runtime DLLs next to `strata.exe`: `sycl9.dll`, `umf.dll`, `libhwloc-15.dll`, `libmmd.dll`, `svml_dispmd.dll`, `ur_win_proxy_loader.dll` and the `ur_adapter_level_zero*.dll` files.

## Use

Back up your run config, then set in it:

```json
"exe": "C:\\path\\to\\strata.exe",
"env": {
  "STRATA_SYCL_QWEN4_BMG_PARTIAL": "1",
  "STRATA_EMBED_HOST": "1"
}
```

The engine log should say `Qwen4 Battlemage resident serving`.

| Switch | Effect |
|---|---|
| `STRATA_KQP_B70_FORCE_G21=1` | Experimental: B70 paths on the B580, see patch 0002 |
| `STRATA_ADAPT_BG=0` | Swaps block the decode loop again |
| `STRATA_NO_ACT_STAGE=1` | No streaming copy of the activations |
| `STRATA_NO_KQVNNI=1` | Previous CPU kernels |
| `STRATA_DECODE_TIMING=1` | Prints where each step spends its time |

## Measure it yourself

```sh
python bench/bench.py --log engine.log --rounds 3
python bench/quality.py
```

`bench.py` uses generated code as the long prompt. The published runs used a private source file of about 10K tokens instead, so your `edit` number is not directly comparable. With `bench.py` the installed build gave 91.7 tok/s over two rounds. Raw numbers are in [`results/`](results), with the outcome of every benchmark question in `results/quality.csv`. Results from other Arc cards are welcome in the issues, including failures.

## Credits

- [Strata](https://github.com/Niko1221/Strata) by Niko1221 and contributors (MIT)
- [#11554](https://github.com/Niko1221/Strata/pull/11554) by xuzhunzhi
- [#11965](https://github.com/Niko1221/Strata/pull/11965) and [#11973](https://github.com/Niko1221/Strata/pull/11973) by xiangyuT
- Patches 0002-0005, scripts and analysis: Claude (Anthropic), co-author, with survivor-os

## License

MIT, the same as Strata. See [LICENSE](LICENSE).
