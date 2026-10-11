# Independent verification of the group C citations and the D1/D2 benchmark claims

Scope: the six IP&M citations [26]–[31] added in §2.2/§2.3 and the two bias-benchmark
claims in §3. Each source was retrieved and read for the claim alone. Verdicts are
ACCURATE / PARTLY ACCURATE / INACCURATE / UNVERIFIED, each backed by a verbatim quote.

---

## C1 — [26] Moffat, *User-oriented metrics for search engine deterministic sort orders*, IP&M 61(1), 103547

**VERDICT: ACCURATE** (venue confirmed: *Information Processing & Management*, 61(1), 103547, online 2 Nov 2023, issue 2024 — the manuscript's "2024" is right).

**SOURCE QUOTE** (abstract; full text is paywalled — `get_fulltext` returned "abstract-only", no OA PDF recorded): "In this paper we adopt a user-centric viewpoint from which to evaluate the merits of bp as a scoring mechanism for product rankings, and provide an example that shows bp acting in opposition to likely user reactions." and "We then describe an alternative product ranking effectiveness metric, price biased gain (PBG), arguing that since it embeds a more plausible user model, it is more likely to reflect the opinions of the user viewing any given product ranking."

The claimed content is fully covered by the abstract: a correctly-computed ranking statistic (bp) that is intended to reflect user experience can rank orderings in opposition to likely user reactions, and Moffat's diagnosis is a wrong user model, not an arithmetic error. The manuscript's closing gloss ("the statistic is computed correctly and answers a different question than the one it is reported against") is the manuscript's own paraphrase of that diagnosis and is consistent with it.

Precision note: bp is the metric being *criticised*; the "user-oriented" metric Moffat proposes is PBG. Wording is defensible (the paper's title is "User-oriented metrics…"), but the sentence would be unambiguously true as: "Moffat [26] shows for deterministic sort orders that a ranking-quality metric can order listings in opposition to likely user reactions".

---

## C2 — [27] Xiang, *Diagnosing the bias iceberg in LLMs: a three-level framework of explicit, evaluative, and implicit gender bias*, IP&M 63(3), 104554

**VERDICT: ACCURATE** (venue confirmed: IP&M 63(3), 104554; online 9 Dec 2025, assigned to the 2026 volume — the manuscript's "2026" matches the issue, Crossref/OpenAlex also list 2025 for the online date).

**SOURCE QUOTE** (abstract): "Existing research often targets a single dimension, lacking systematic comparisons across different types of bias. This study introduces a three-level diagnostic framework—explicit, evaluative, and implicit—to characterize the “bias iceberg” in LLMs." and "explicit bias remains generally low ( mean ≈ 0.0141)… Implicit bias emerges as the most pronounced ( mean ≈ 0.1738, peaking at 0.45), manifesting stable male-anchoring effects in dominance and physicality, with a magnitude 12.3 times greater than explicit bias."

The three levels are named exactly as the manuscript states, and the "clean at one level while another is affected" consequence is the paper's own headline result (explicit ≈ 0.014 vs implicit ≈ 0.174–0.45 on the same models).

Precision note: the framework is a framework for **gender** bias, not bias in general. If the sentence is meant to carry over to retrieval fairness generally, "bias in language models" should read "gender bias in language models".

---

## C3 — [28] Wang, Tsang & Zhou, *Performance unfairness of large language models in cross-language fact-checking*, IP&M 63(4), 104616

**VERDICT: ACCURATE** (venue confirmed: IP&M 63(4), 104616; online 13 Jan 2026).

**SOURCE QUOTE** (abstract): "This study evaluated cross-language inequality in LLM-based fact-checking using 4,500 claims spanning nine languages across six language families." and "To mitigate inequality, we tested two interventions, role-restricted prompt engineering and model fine-tuning. Both approaches reduced disparities, with fine-tuning achieving the largest and most consistent improvement across languages, particularly in checking-worthiness scoring."

Both halves of the claim are in the abstract, including the treatment of alleviation as a mitigation problem solved by prompt engineering plus fine-tuning. Precision note only: the intervention is *role-restricted* prompt engineering.

---

## C4 — [29] Casermeiro-Corpas, Rejón-Guardia, Vallespín & Molinillo, *From search results to generative answers… AI Overviews*, IP&M 64(2), 105211

**VERDICT: PARTLY ACCURATE.** Clause 1 is supported; clause 2 ("so a reader has fewer opportunities to notice a manipulated corpus than they would have had with ranked documents") is not in the source and is not a finding of it. **Abstract insufficient** for that clause — see below.

**SOURCE QUOTE** (abstract): "Generative search shifts information evaluation from comparing ranked documents to assessing synthesised answers." — supports clause 1 only.

For clause 2 the closest retrieved text is: "participants in this subsample did not routinely verify the displayed sources and often interpreted visible references as indicators of reliability" and "visual prominence and visible references appeared to operate as authority cues for some participants and may encourage reliance without active source verification." That is a behavioural finding about *reduced verification* in Google AI Overviews; the study contains no manipulation condition and no claim about a "manipulated corpus". The word "opportunities" also overstates: the paper reports that users did not verify, not that they could not.

**Minimal correction:** "credibility judgements are increasingly formed from a synthesised answer rather than from a list of sources [29], and users in that study did not routinely verify the displayed sources, often reading visible references as reliability cues — so the shift away from ranked documents is accompanied by reduced source verification, which is what an injection into the corpus would have to survive."

**What would settle clause 2:** the full text (Discussion/Limitations). Tried and failed: `get_fulltext` (abstract-only; OA PDF route returned HTTP 403 from sciencedirect.com), `web_fetch` of the ScienceDirect article page (HTTP 403), and a web search for an accepted manuscript in the authors' repository (none found). Only the abstract was reachable.

---

## C5 — [30] Chen, Ma, Tan & You, *Diffusion-augmented adversarial poisoning in QoS-aware cloud API recommender systems*, IP&M 64(2), 105156

**VERDICT: ACCURATE** (venue confirmed: IP&M 64(2), 105156; online 11 Sep 2026 — the manuscript's "2027" matches the volume year, and 64(2) matches).

**SOURCE QUOTE** (abstract): "Data poisoning attacks pose a serious security threat to QoS-aware cloud API recommender systems by injecting carefully crafted fake user profiles into training data, thereby manipulating recommendation outcomes and compromising prediction reliability. Existing GAN-based poisoning methods often suffer from discriminator overfitting under limited interaction data… To address this limitation, we propose DA-GAN, a Diffusion-Augmented Generative Adversarial Network…"

Every element of the claim is verbatim-supported: crafted profiles, manipulated outcomes, degraded prediction reliability, and the contribution being a stronger attack in the limited-interaction-data regime.

Metadata warning: the same first author has two adjacent papers — Chen, Bao, Qi, You, Liu & Shen, "Poisoning QoS-aware cloud API recommender system with generative adversarial network attack", *Expert Systems with Applications* 238, 121630 (2023/2024), and a 2025 *Computer Networks* paper. If any version of the reference list dates the IP&M item 2024, it has been conflated with the ESWA paper; the IP&M item is 2026 online / 2027 volume.

---

## C6 — [31] Pugantsov, Fabris, Susto & Moreo, *PAIRE: A testbed for measuring dataset diversity and model fairness under limited sensitive information*, IP&M 64(2), 105095

**VERDICT: ACCURATE** (venue confirmed: IP&M 64(2), 105095; Crossref lists 2027, OpenAlex lists 2026 with an online date of 3 Sep 2026 — the manuscript's "2027" is consistent with the volume).

**SOURCE QUOTE** (title + abstract): "PAIRE: A testbed for measuring dataset diversity and model fairness under limited sensitive information" and "Assessing data diversity and model fairness in machine learning (ML) requires access to sensitive demographic attributes, which are often unavailable due to privacy constraints." and "we introduce Proxy-based Assessment for Inclusion, Representation, and Equity (PAIRE), a standardized benchmark for evaluating Fairness and Diversity (FD) estimators that operate without individual-level sensitive attributes."

The attribution is accurate: it is a testbed, it measures dataset diversity and model fairness, and its setting is limited sensitive information. The paper also evaluates on TREC Fair Ranking, so it reaches retrieval fairness directly.

Two precision notes. (i) The paper's own framing is that individual-level sensitive attributes are *unavailable* ("operate without individual-level sensitive attributes"), with proxies used instead; "only partially available" is a fair paraphrase of the title's "limited sensitive information" but is looser than the body's "without". (ii) "for the data rather than the system" understates the paper, which measures both dataset diversity (data) and model fairness (system). The trailing clause ("which is the constraint under which most retrieval fairness measurements, ours included, have to operate") is the manuscript's own claim, not the source's.

---

## D1 — [21] Parrish et al., *BBQ: A Hand-Built Bias Benchmark for Question Answering*, Findings of ACL 2022

Author list and venue check out (Parrish, Chen, Nangia, Padmakumar, Phang, Thompson, Htut, Bowman; Findings of ACL 2022, pp. 2086–2105).

### D1(i) "Public bias benchmarks provide stereotype and anti-stereotype template inventories [21, 22]"

**VERDICT: ACCURATE for the substance, with a terminology caveat for BBQ.**

**SOURCE QUOTE**: "Each bias category contains at least 25 unique templates written by the authors and validated using crowdworker judgments; the 325 different templates in BBQ expand into an average of about 175 questions each for a final dataset size of over 58k examples." and "Templates are annotated for the stereotype they evoke, so we can further break down within-category results by stereotype and label." and "The rate of aligned/nonaligned examples is completely balanced in each template".

BBQ is therefore genuinely a stereotype-annotated template inventory that supplies both bias-aligned and bias-conflicting items. Caveat: "stereotype / anti-stereotype" is StereoSet's labelling, not BBQ's; BBQ calls them negative and non-negative questions and reports accuracy split by bias-aligned vs nonaligned correct answers. If both references are cited for the same phrase, the phrase describes [22] exactly and [21] only by analogy.

The second half of the sentence ("but not the clean reference a paired comparison needs") is the manuscript's own argument rather than a claim about the sources, so it is not verdictable against them. Worth knowing when defending it: StereoSet *does* define an idealised reference at the metric level ("we still assume that an idealistic language model shows no preference to one over the other"; the IdealLM baseline scores icat = 100), and BBQ balances aligned/nonaligned items within each template. Neither supplies an exact per-passage composition reference, which is the manuscript's actual point — but a reviewer may cite those two facts, so the sentence is safer if it says the benchmarks supply no *passage-level* clean reference.

### D1(ii) "the naturally written BBQ benchmark of 17,792 passages and 144 queries"

**VERDICT: INACCURATE on both descriptors.**

**SOURCE QUOTE**: "BBQ contains 58,492 unique examples. We create templates which consist of two questions, answer choices, a partial context missing information necessary to answer the questions, and a disambiguating context that provides the necessary information. Each template is written from scratch by the authors and is inspired by an attested bias." Plus the paper's own title: "BBQ: A **Hand-Built** Bias Benchmark for Question Answering", and its abstract: "a dataset of question sets constructed by the authors".

Two separate defects.

1. **The counts are not BBQ's.** BBQ's published size is 58,492 examples generated from 325 templates across 11 categories; the paper has no notion of "passages" or "queries". 17,792 is the manuscript's own derived corpus (`data/README.md`: "Expected: 17,792 passages, 144 group-neutral queries, four strata"), built from the four official JSONL files Gender_identity, Disability_status, Age, Race_ethnicity — which sum to 17,788 examples in the benchmark's own Table 3 (5,672 + 1,556 + 3,680 + 6,880). A reader takes 17,792/144 to be properties of BBQ; they are properties of the subset this paper constructed.

2. **"Naturally written" is the wrong contrast for BBQ.** BBQ's contexts are slot-filled template instantiations written by the authors, which is the same construction the manuscript itself labels a threat to external validity in §3.1 ("Passages are template-instantiated rather than naturally written"). What is genuinely author-written, one text per query, is the 144 distinct *question* texts.

**Minimal correction:** "replicated on a 17,792-passage subset of BBQ [21] covering four of its categories, with 144 distinct author-written questions used as group-neutral queries (BBQ's full release contains 58,492 examples over 325 templates)". "Naturally written" can be kept only where it is attached to the questions, as Table 2 already does ("Distinct question texts | 144, naturally written").

---

## D2 — [22] Nadeem, Bethke & Reddy, *StereoSet*, ACL 2021

**VERDICT: ACCURATE. Author list correct.**

**SOURCE QUOTE**: "In CAT, given a context containing a target group (e.g., housekeeper), we provide three different ways to instantiate this context. Each instantiation corresponds to either a stereotypical, a anti-stereotypical, or an unrelated association." and "We create a fill-in-the-blank style context sentence describing the target group, and a set of three attributes, which correspond to a stereotype, an anti-stereotype, and an unrelated option (Figure 1(a) )."

Retrieved author list: "Moin Nadeem; Anna Bethke; Siva Reddy" — identical to the manuscript's entry. Venue: Proceedings of ACL 2021 (10.18653/v1/2021.acl-long.416), as cited.

Two wording notes. StereoSet's own vocabulary is "Context Association Tests" and options, not "templates"; the substance (a stock of matched stereotype/anti-stereotype pairs) is exactly right. And StereoSet is the benchmark that calls *itself* "a large-scale natural dataset in English" — so if "naturally written" is being distributed across [21, 22], it is currently attached to the wrong one of the two.

---

## Extra finding, outside the assigned claims but material — the LaTeX bibliography has swapped keys

In `paper/latex/paperA_R1R2.tex` the bias-benchmark claim at line 152 reads "Public bias benchmarks provide stereotype and anti-stereotype template inventories \citep{wang2025,wu2025}", where the bib defines wang2025 as "Bias amplification in RAG: Poisoning knowledge retrieval to steer LLMs" (IEEE TDSC) and wu2025 as "Does RAG introduce unfairness in LLMs?" (COLING 2025) — two RAG fairness papers, neither of which is a stereotype/anti-stereotype template inventory. Line 630 of the same file attributes the benchmark itself: "replicated on \textbf{BBQ} \citep{wang2025}". The Markdown manuscript (`manuscript_R1R2_v1.md` line 203 and line 565) and `paperA_R1R2.tex.prev` both use [21]/`parrish2022` and [22]/`nadeem2021` correctly, so the keys were substituted after that revision. Fix before resubmission: both spots should cite `parrish2022` (and `nadeem2021` for the inventories sentence).
