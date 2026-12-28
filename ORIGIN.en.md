# Why this experiment / Origin

> An independent experiment log, not official documentation for KVMem or Radiance.  
> "I" here is an ordinary local-inference tinkerer; AI was the tool I used for much of the porting work.

> **Author:** AAA电子藏品赤鱼茶煎饼 (GitHub [@TawnyPancake932CHILTZ](https://github.com/TawnyPancake932CHILTZ), repository owner) — this AI-assisted experimental project was initiated, validated on real hardware, organized, and published by the author.

## How a Bilibili video started it

I first came across this video on Bilibili:

- [BV1etUXzyEeS](https://www.bilibili.com/video/BV1etUXzyEeS/)

In the video, someone ran **Radiance 2.9.0** with **32 GB of RAM and an RX 9070 XT**, with **DFlash2-7** enabled, and the speed was astonishing. I thought: an RX 7800 XT is RDNA3 too — can I try the same idea on 16 GB?

I imitated the setup and the speed was indeed good, but the context in that setup was only **32K**. That is too short for long documents, codebases, or long conversations. So I started wondering: can I bring in **KVMem**'s eviction / replay capability and push the context much further?

## From 32K to long context

When I looked into it, I found that KVMem's Radiance integration at the time only targeted **Radiance 2.2.0**, while I wanted to run **2.9.0**. A lot had changed in between: interfaces, ABI, observer lifecycle, and DFlash-related code.

I had a thought:

> Could I ask AI to write a patch that makes KVMem "force-compatible" with Radiance 2.9.0?

We actually did it. The approach was not to drag all of Radiance 2.2.0 over. Instead:

- use Radiance 2.9.0 as the base;
- migrate the KVMem adapter, observer lifecycle, and patches that had already been proven on 2.2.0;
- adapt to the 2.9 / Qwen4 differences: i8 KV, the `kv_qsa_bkey` auxiliary group, DFlash2-7, bounded residency, prefix leases, and so on;
- verify incrementally with A/B tests, long-context retrieval, and stress runs.

## The result: yes, the context got much longer — but decode got slower

For me this was a slightly surprising outcome: long context worked, but the price was mostly paid in decode.

- Logical context reached **96K**, with a **90K-class prompt + early-fact retrieval** verified correct;
- after fixing the **prefix cache**, a 15K multi-turn continuation cut TTFT from roughly 22 seconds to **about 1.3 seconds**;
- but decode dropped from the baseline's **40–45 tok/s** to **20–35 tok/s**, depending on content, context length, and DFlash acceptance;
- prefill did not get noticeably worse; on a 15K prompt KVMem prefill was around 686–710 tok/s versus a baseline of 538–542 tok/s. The real cost sits in observer synchronisation and the disabled decode pipeline.

So this is not a "we made everything faster" success story. It is closer to an engineering experiment that **traded decode speed for context length**.

## Pitfalls along the way

1. **It was never just a version bump**  
   The gap between 2.2 and 2.9 was not only CMake files. Observer lifecycle, KV layout, Qwen4's auxiliary QSA group, and DFlash2's accepted-state handling all had to be dealt with together.

2. **The prefix cache was broken at first**  
   - `snapshot omitted native pages`
   - `snapshot does not cover the native execution view`
   - prefix restore page-allocation failures  
   In the end, the aux `kv_qsa_bkey` native group was not in the `PrefixLease` capture/restore path, and the expert slab had borrowed KV tail pages. Only after those were fixed did prefix reuse actually hit.

3. **The ahead pipeline had boundary bugs**  
   - Near the 24.5K budget, one verify block too little was reserved, and the worker exited with an error;
   - when a streaming client aborted mid-request, the orphaned ahead step led `begin` to believe there was still an emitted token to consume, and it took the worker down again.
   
   These were only caught later by a 6500-token pressure run across the budget and by deliberately disconnecting a streaming request.

4. **AI "brain fog" and fix loops**  
   I relied heavily on AI to move interfaces across two repositories. Over long debugging sessions it showed the usual failure modes:
   - repeating the same hypothesis and the same fix after the context got long;
   - calling something "fixed" because it looked like it ran, only for it to crash in the stress test;
   - mixing up versions, commit hashes, and file locations;
   - adding more patches inside a wrong direction instead of returning to a minimal repro.  
   
   My lesson: **AI is good at fast cross-repo porting and proposing candidates, but validation has to come from logs, minimal repros, and rollbackable commits.**  
   Many times the loop was: AI proposed a hypothesis → I checked the log → the hypothesis failed → revert → try another direction.

5. **Semantic repetition is not fully solved**  
   With budget 24576, a 4500-token reasoning run stayed coherent. But a 6500-token run crossing the budget with a prefix hit still showed semantic repetition near the tail ("Hector Ruiz / no / Hector Ruiz").  
   I tried DRY 0.8; it did not solve it, it just changed the loop topic. It was reverted. That is left for a future loop guard.

## What I hope this repository leaves behind

- a reproducible **Windows + RDNA3 + KVMem long-context experiment**;
- A/B data, failures, and known limitations stated as honestly as possible;
- a reminder for anyone following: **long context is possible, but decode cost, observer synchronisation, DFlash acceptance, and long-reasoning repetition need to be looked at separately**;
- one personal takeaway: sometimes a thought like "what if AI just force-ports these two incompatible projects" actually can join them; but once they are joined, the engineering has only just begun.

## What I want to try next

- extend captureless ahead from the headroom window to the intervals between selections;
- a complete observer pipeline for pressure steps, or GPU-side statistics;
- semantic-repetition detection and abort for long reasoning;
- a sustained 90K benchmark and an SSD-only run;
- keep using the baseline for ≤64K, while KVMem focuses on >native context and prefix continuation.

## Credits and sources

- [KVMem](https://github.com/kvmem/kvmem): the upstream project for memory eviction / replay and the Radiance adapter;
- the authors and contributors of Radiance / Qwen4 / DFlash2;
- the author and commenters of the Bilibili video that started this;
- and the AI that helped move code across repositories and walked into the same pits with me.

> Note: video title, creator, and publish date should be filled in before publishing. This is a personal account and does not represent the position of any upstream project.
