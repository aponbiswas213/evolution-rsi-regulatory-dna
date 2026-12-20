# Evolution–RSI manuscript — references 1–17 verified against primary sources

Prepared 2026-12-20 (proactive preparation; nothing submitted or published;
`MANUSCRIPT.md` not edited). Each reference was checked against the
publisher / PubMed / arXiv / Zenodo record page named under "Source checked".
Anything not visible on the primary record is marked **unconfirmed** rather
than filled in by pattern.

## Headline findings

- **Ref 16 title is wrong.** DOI 10.1038/s41586-026-10121-6 is not
  "Saturation mutagenesis (SatMut)"; it is "Functional dissection of complex
  trait variants at single-nucleotide resolution", *Nature*, published
  25 Feb 2026, 32 authors (Layla Siraj … Ryan Tewhey), no volume/pages
  assigned yet in publisher/PubMed records.
- **Ref 7 conflates two different Lange et al. papers.** The manuscript title
  "Discovering evolution strategies via meta-black-box optimization" is
  arXiv:2211.11260 (ICLR 2023); the cited arXiv:2304.03995 is "Discovering
  Attention-Based Genetic Algorithms via Meta-Black-Box Optimization"
  (GECCO '23). "Learned Genetic Algorithms" is a method name, not a title.
  The Introduction sentence ("Learned and meta-evolved genetic-algorithm
  operators…") matches the arXiv:2304.03995 paper, so the drop-in list below
  uses that one — author to confirm this is the intended citation.
- **Ref 9 title matches neither arXiv version.** v1 (26 May 2026):
  "Self-Improvement Imitation with Biologically Guided Search for Protein
  Design Under Oracle Budgets" (Ashima Khanna & Dominik Grimm). v2
  (24/25 Nov 2026): "Oracle-Budgeted Protein Design with Stochastic Search
  and Iterative Imitation" (Ashima Khanna-Reiter & Dominik G. Grimm),
  NeurIPS 2026. Note v2 softens performance claims vs v1 — cite the version
  actually relied on.
- **Ref 8 title is truncated and authors omitted.** Exact title:
  "EnzymeRSI: A dual-loop recursive self-improvement system for enzyme
  design"; authors Genoria AI Team, Yuejie Hou, Lixiang Yang, Yisi Liu,
  Weiting Tang, Yueyuxiao Yang, Meng Yang; v1 4 Nov 2026, v2 8 Nov 2026.
- **Ref 15 (Zenodo 17453603) could not be verified at all** from the primary
  record via search/fetch: exact title, creators, year, version, DOI form
  and the asserted CC-BY-4.0 licence are all unconfirmed. Needs a direct
  live-browser check of the record page before submission.
- **Dataset licences for refs 10, 11, 13 were not displayed** on the Zenodo
  record pages checked, and ref 17's CC BY-NC 4.0 is only secondarily
  corroborated (record fetch returned HTTP 403). Do not present any of these
  licences as record-stated until the record metadata is read directly.
  In particular the manuscript Methods claim "CC BY per OpenAIRE" for
  Zenodo 7395397 remains unconfirmed against the Zenodo record itself.
- Refs 1 and 2 are correct as cited. Refs 3, 4, 5, 6, 12, 14 are correct in
  substance but incomplete (missing volume/pages, authors, or — ref 4 —
  "(TACO)" wrongly appended to the title; TACO is the method name).

---

## Per-reference verification

### 1. Rafi et al., *Nature Biotechnology* 2025
- **Verdict:** verified as-is.
- **Corrected full citation:** Abdul Muntakim Rafi, Daria Nogina, Dmitry
  Penzar, Dohoon Lee, Danyeong Lee, Nayeon Kim, Sangyeup Kim, Dohyeon Kim,
  Yeojin Shin, Il-Youp Kwak, Georgy Meshcheryakov, Andrey Lando, Arsenii
  Zinkevich, Byeong-Chan Kim, Juhyun Lee, Taein Kang, Eeshit Dhaval
  Vaishnav, Payman Yadollahpour; Random Promoter DREAM Challenge Consortium;
  Sun Kim, Jake Albrecht, Aviv Regev, Wuming Gong, Ivan V. Kulakovskiy,
  Pablo Meyer & Carl G. de Boer. "A community effort to optimize
  sequence-based deep learning models of gene regulation." *Nature
  Biotechnology* 43(8), 1373–1383 (August 2025; epub 11 Oct 2024).
  DOI: 10.1038/s41587-024-02414-w. PMID: 39394483.
- **Wrong/missing in manuscript:** nothing substantive; issue number (8)
  and epub date omitted. The 2024 in the DOI is the online-publication year,
  not an error.
- **Source checked:** https://pubmed.ncbi.nlm.nih.gov/39394483/

### 2. Vaishnav et al., *Nature* 2022
- **Verdict:** verified as-is.
- **Corrected full citation:** Eeshit Dhaval Vaishnav, Carl G. de Boer,
  Jennifer Molinet, Moran Yassour, Lin Fan, Xian Adiconis, Dawn A. Thompson,
  Joshua Z. Levin, Francisco A. Cubillos & Aviv Regev (10 authors). "The
  evolution, evolvability and engineering of gene regulatory DNA." *Nature*
  603(7901), 455–463 (2022; published 9 Mar 2022). DOI:
  10.1038/s41586-022-04506-6. PMID: 35264797.
- **Wrong/missing in manuscript:** nothing substantive; issue number 7901
  omitted. (No Oxford comma in the version of record.)
- **Source checked:** https://www.nature.com/articles/s41586-022-04506-6

### 3. Shen, Kudla & Oyarzún, *CSBJ* 2025
- **Verdict:** verified with corrections (lead confirmed independently).
- **Corrected full citation:** Yuxin Shen, Grzegorz Kudla & Diego A.
  Oyarzún. "Optimization of regulatory DNA with active learning."
  *Computational and Structural Biotechnology Journal* 27, 4384–4392 (2025;
  available online 4 Oct 2025). DOI: 10.1016/j.csbj.2025.09.033.
  PMID: 41142759; PMCID: PMC12553016.
- **Wrong/missing in manuscript:** volume and pages missing — add
  27:4384–4392. Full names: Yuxin Shen, Grzegorz Kudla, Diego A. Oyarzún.
- **Source checked:** https://pubmed.ncbi.nlm.nih.gov/41142759/

### 4. Yang et al. (TACO), ICLR 2025
- **Verdict:** verified with corrections.
- **Corrected full citation:** Zhao Yang, Bing Su, Chuan Cao & Ji-Rong Wen
  (4 authors). "Regulatory DNA Sequence Design with Reinforcement
  Learning." *International Conference on Learning Representations (ICLR)
  2025*, conference paper / poster 30369.
  https://iclr.cc/virtual/2025/poster/30369
- **Wrong/missing in manuscript:** "(TACO)" is not part of the title (TACO =
  TFBS-Aware Cis-Regulatory Element Optimization, the method name) — remove
  from title. Full author list missing. OpenReview ID **unconfirmed** from a
  primary source (a secondary BibTeX listing gives forum id F4IMiNhim1, but
  the OpenReview page itself returned only a verification screen) — do not
  cite it as verified.
- **Sources checked:** https://iclr.cc/virtual/2025/poster/30369 ;
  https://proceedings.iclr.cc/paper_files/paper/2025/file/b65b7e0d910fbb9f05b2c1d241e7ade1-Paper-Conference.pdf

### 5. Sinai et al. (AdaLead), arXiv:2010.02141
- **Verdict:** verified with corrections (incomplete authors).
- **Corrected full citation:** Sam Sinai, Richard Wang, Alexander Whatley,
  Stewart Slocum, Elina Locane & Eric D. Kelsic (6 authors). "AdaLead: A
  simple and robust adaptive greedy search algorithm for sequence design."
  arXiv:2010.02141 [cs.LG], submitted 5 Oct 2020. No journal/conference
  (journal-ref) shown on the arXiv record checked; arXiv-issued DOI
  unconfirmed from the extracted record.
- **Wrong/missing in manuscript:** title/ID/year correct; other five authors
  missing.
- **Source checked:** https://arxiv.org/abs/2010.02141

### 6. Taskiran et al., *Nature* 2024
- **Verdict:** verified with corrections (incomplete details).
- **Corrected full citation:** Ibrahim I. Taskiran, Katina I. Spanier,
  Hannah Dickmänken, Niklas Kempynck, Alexandra Pančíková, Eren Can Ekşi,
  Gert Hulselmans, Joy N. Ismail, Koen Theunis, Roel Vandepoel, Valerie
  Christiaens, David Mauduit & Stein Aerts (13 authors). "Cell-type-directed
  design of synthetic enhancers." *Nature* 626(7997), 212–220 (Feb 2024;
  epub 12 Dec 2023). DOI: 10.1038/s41586-023-06936-2. PMID: 38086419.
- **Wrong/missing in manuscript:** volume 626, issue 7997, pages 212–220 and
  12 further authors missing. Issue year is 2024 (epub 2023).
- **Source checked:** https://pubmed.ncbi.nlm.nih.gov/38086419/

### 7. Lange et al. — CONFLATION, must fix
- **Verdict:** verified with corrections — **incorrect as written**: title
  of one paper spliced onto the arXiv ID of another.
- **Option A (matches cited arXiv:2304.03995 and the Introduction's
  "genetic-algorithm operators" wording; used in drop-in list):** Robert
  Tjarko Lange, Tom Schaul, Yutian Chen, Chris Lu, Tom Zahavy, Valentin
  Dalibard & Sebastian Flennerhag (7 authors). "Discovering Attention-Based
  Genetic Algorithms via Meta-Black-Box Optimization." arXiv:2304.03995,
  submitted 8 Apr 2023. *Proceedings of the Genetic and Evolutionary
  Computation Conference (GECCO '23)*, pp. 929–937, ACM, 2023.
  DOI: 10.1145/3583131.3590496.
- **Option B (matches manuscript title):** Robert Tjarko Lange, Tom Schaul,
  Yutian Chen, Tom Zahavy, Valentin Dallibard, Chris Lu, Satinder Singh &
  Sebastian Flennerhag (8 authors). "Discovering Evolution Strategies via
  Meta-Black-Box Optimization." arXiv:2211.11260 (v1 21 Nov 2022, rev.
  2 Mar 2023). ICLR 2023 conference paper. (Note author-order and
  Dalibard/Dallibard spelling differences between the two records — copy
  from whichever paper is cited.)
- **Wrong/missing in manuscript:** title does not match arXiv:2304.03995;
  "/ Learned Genetic Algorithms" is not part of any title; venue/pages and
  full authors missing. **Author decision needed:** evolution strategies
  (Option B) or learned genetic algorithms (Option A)?
- **Sources checked:** https://arxiv.org/pdf/2304.03995 ;
  https://dblp.org/db/conf/gecco/gecco2023.html ; arXiv author listing for
  Schaul, T. (both papers, authors, dates).

### 8. EnzymeRSI, arXiv:2611.06321
- **Verdict:** verified with corrections (lead confirmed exactly; a v2
  exists).
- **Corrected full citation:** Genoria AI Team, Yuejie Hou, Lixiang Yang,
  Yisi Liu, Weiting Tang, Yueyuxiao Yang & Meng Yang (7 author entries, in
  that order). "EnzymeRSI: A dual-loop recursive self-improvement system for
  enzyme design." arXiv:2611.06321 [cs.AI]. v1 submitted 4 Nov 2026; latest
  version v2, 8 Nov 2026 (same title/authors per arXiv mirrors; v2 comments
  field unconfirmed). DOI: 10.48550/arXiv.2611.06321 (shown as pending
  registration).
- **Wrong/missing in manuscript:** title missing "A" and "system"; all
  authors missing; version/date missing. Warning: the Genoria website uses
  a different title ("…Recursive Self-Improving System for Enzyme
  Engineering") and drops "Genoria AI Team" — do not cite that version.
- **Source checked:** https://arxiv.org/abs/2611.06321v1

### 9. Khanna-Reiter & Grimm (SILO), arXiv:2605.26690
- **Verdict:** verified with corrections (lead confirmed; manuscript title
  matches neither version).
- **Corrected full citation (current version):** Ashima Khanna-Reiter &
  Dominik G. Grimm. "Oracle-Budgeted Protein Design with Stochastic Search
  and Iterative Imitation." arXiv:2605.26690v2 (2026). 40th Conference on
  Neural Information Processing Systems (NeurIPS 2026), per v2 PDF footer.
- **Version history:** v1, 26 May 2026, title "Self-Improvement Imitation
  with Biologically Guided Search for Protein Design Under Oracle Budgets",
  authors "Ashima Khanna" & "Dominik Grimm", marked Preprint. v2 PDF stamped
  24 Nov 2026 (announced 25 Nov 2026): new title above, authors
  Khanna-Reiter & Dominik G. Grimm, NeurIPS 2026 footer; SILO expanded as
  "Self-improvement Imitation Learning Optimization". arXiv Comments field
  and arXiv DOI **unconfirmed** from extracted records (venue confirmed from
  the v2 PDF itself).
- **Wrong/missing in manuscript:** "SILO: self-improvement imitation for
  protein design" is a paraphrase, not either title; author form outdated;
  venue/version missing. If manuscript claims come from v1, note v2 softens
  them ("competitive performance", significance on two/four landscapes) —
  cite the version relied on.
- **Sources checked:** https://arxiv.org/pdf/2605.26690 (v2);
  https://pdfs.assets.alphaxiv.org/2605.26690v1.pdf (v1)

### 10. DREAM Challenge data, Zenodo 7395397
- **Verdict:** verified with corrections; **licence unconfirmed**.
- **Corrected full citation:** Rafi, Abdul Muntakim (2023). *Random
  Promoter DREAM Challenge 2022: Predicting gene expression using millions
  of random promoter sequences*. Version v1. Zenodo. DOI:
  10.5281/zenodo.7395397. Published 25 Apr 2023 (updated 2023-04-26).
- **Licence:** no licence/rights statement displayed on the record page
  checked — the manuscript's OpenAIRE-based "CC BY" claim is **unconfirmed
  against the primary record** and should not be presented as record-stated
  without record/API/DataCite metadata.
- **Wrong/missing in manuscript:** sole creator (Abdul Muntakim Rafi),
  exact longer title, year/date and version missing. Caution: a later
  near-identical Rafi Zenodo record exists (DOI 10.5281/zenodo.10633252,
  2024; version relationship not verified) — do not silently swap if the v1
  files were used.
- **Source checked:** https://zenodo.org/records/7395397

### 11. Vaishnav et al. data, Zenodo 4436477
- **Verdict:** verified with corrections; **licence and record creator list
  unconfirmed**.
- **Corrected citation (unconfirmed elements marked):** Vaishnav, Eeshit
  Dhaval, et al. [record creator list unconfirmed — names not rendered in
  extracted record text] (2022). *The evolution, evolvability and
  engineering of gene regulatory DNA*. Version v1. Zenodo record 4436477;
  DOI 10.5281/zenodo.4436477 [standard Zenodo form; not displayed in
  extracted record text]. Published 9 Mar 2022. Record type shown as
  "Journal article", "Open"; description: all data and trained models
  associated with the manuscript (DOI 10.1038/s41586-022-04506-6).
- **Licence:** no licence/rights statement displayed on the record page
  checked. Do not infer from article/preprint licences. (The associated
  *Nature* paper's 10 authors are listed under ref 2; do not substitute
  them as record creators without metadata confirmation.)
- **Wrong/missing in manuscript:** "random promoter expression data" is a
  paraphrase, not the record title; year, version, DOI missing; record also
  contains trained models.
- **Source checked:** https://zenodo.org/records/4436477

### 12. Gosai et al., *Nature* 2024
- **Verdict:** verified with corrections (incomplete details).
- **Corrected full citation:** Sager J. Gosai, Rodrigo I. Castro, Natalia
  Fuentes, John C. Butts, Kousuke Mouri, Michael Alasoadura, Susan Kales,
  Thanh Thanh L. Nguyen, Ramil R. Noche, Arya S. Rao, Mary T. Joy, Pardis C.
  Sabeti, Steven K. Reilly & Ryan Tewhey (14 authors). "Machine-guided
  design of cell-type-targeting cis-regulatory elements." *Nature*
  634(8036), 1211–1220 (2024; online 23 Oct 2024, issue 31 Oct 2024).
  DOI: 10.1038/s41586-024-08070-z. PMID: 39443793.
- **Wrong/missing in manuscript:** volume/issue/pages 634(8036):1211–1220
  and 13 further authors missing.
- **Sources checked:** https://pubmed.ncbi.nlm.nih.gov/39443793/ ;
  https://doi.org/10.1038/s41586-024-08070-z

### 13. Gosai et al. MPRA dataset, Zenodo 10698013 / 10698014
- **Verdict:** verified with corrections; **licence unconfirmed**; record
  number vs DOI discrepancy must be handled explicitly.
- **Corrected full citation:** Gosai, Sager; Castro, Rodrigo; Fuentes,
  Natalia; Butts, John; Mouri, Kousuke; Alasoadura, Michael; Kales, Susan;
  Nguyen, Thanh Thanh; Noche, Ramil; Rao, Arya; et al. (14 authors total;
  final four not displayed in extraction) (2023; updated 2 Oct 2024).
  *Machine-guided design of cell-type-targeting cis-regulatory elements*.
  Version 1.0. Zenodo record 10698014. DOI cited by *Nature* for the data
  deposit: 10.5281/zenodo.10698013.
- **Details:** the landing page reached from *Nature*'s data-availability
  link is record **10698014** (published 9 Aug 2023, Version 1.0, updated
  2024-10-02), described as "Supplemental data and resources for the
  manuscript…"; it contains `DATA-Table_S2__MPRA_dataset.txt` but is
  broader (code, MPRA datasets, models, notebooks, raw images). *Nature*
  ref 96 instead cites "Data for 'Machine-guided design of cell
  type-targeting cis-regulatory elements'. Zenodo 10.5281/zenodo.10698013
  (2024)" — different title wording and year. Whether 10698013 is a
  concept/all-versions DOI was **not confirmed** (DOI fetch returned 403).
- **Licence:** no licence/rights statement displayed on the record page
  checked. Do not infer from the article's CC BY 4.0.
- **Wrong/missing in manuscript:** "MPRA dataset (Table S2)" is not the
  record title and understates contents; DOI, version/dates, author count
  missing; 10698013 vs 10698014 distinction unaddressed.
- **Sources checked:** https://zenodo.org/records/10698014 ;
  https://pmc.ncbi.nlm.nih.gov/articles/PMC11525185/

### 14. Kircher et al., *Nature Communications* 2019
- **Verdict:** verified with corrections (incomplete).
- **Corrected full citation:** Martin Kircher, Chenling Xiong, Beth Martin,
  Max Schubach, Fumitaka Inoue, Robert J. A. Bell, Joseph F. Costello, Jay
  Shendure & Nadav Ahituv (9 authors). "Saturation mutagenesis of twenty
  disease-associated regulatory elements at single base-pair resolution."
  *Nature Communications* 10, 3583 (2019; published 8 Aug 2019).
  DOI: 10.1038/s41467-019-11526-w. PMID: 31395865.
- **Wrong/missing in manuscript:** eight further authors, volume 10 and
  article number 3583 missing; title/journal/year/DOI correct.
- **Sources checked:** https://www.nature.com/articles/s41467-019-11526-w ;
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6687891/

### 15. MPRA-MNIST processed saturation table, Zenodo 17453603
- **Verdict:** **could not verify.**
- **Corrected citation:** cannot be supplied reliably from sources reached.
  The Zenodo record page itself could not be retrieved/indexed via
  search/fetch (bare-number searches collide with an unrelated PMID).
  **Unconfirmed:** exact record title (manuscript wording may be a
  description, not the title), creators, publication year/date, version,
  full DOI form, and the asserted **CC-BY-4.0 licence** including its exact
  record wording. Context confirmed only: MPRA-MNIST is a real standardized
  MPRA dataset/toolkit whose Kircher2019 module derives from Kircher et al.
  2019 and retrieves datasets via Zenodo — that does not verify this record.
- **Wrong/missing in manuscript:** creators, exact title, year, version,
  full DOI missing; licence asserted without verified record wording.
- **Sources checked:** https://github.com/autosome-ru/MPRA-MNIST and its
  Kircher2019 module page; Zenodo record 17453603 itself not reached.
  **Action:** open the record directly in a live browser and transcribe
  creators/title/year/version/licence verbatim before submission.

### 16. Siraj et al., *Nature* 2026
- **Verdict:** verified with corrections — **manuscript title is wrong**
  (lead confirmed independently).
- **Corrected full citation:** Layla Siraj, Rodrigo I. Castro, Hannah B.
  Dewey, Susan Kales, John C. Butts, Thanh Thanh L. Nguyen, Masahiro Kanai,
  Daniel Berenzy, Kousuke Mouri, Qingbo S. Wang, Petko P. Fiziev, Kristin
  Tsuo, Zachary R. McCaw, Sager J. Gosai, François Aguet, Ran Cui, Irfahan
  Kassam, Jeremy McRae, Christopher M. Vockley, Caleb A. Lareau, Sergey
  Abramov, Alexandr Boystov, Jeff Vierstra, Yukinori Okada, Alexander
  Gusev, Thouis R. Jones, Eric S. Lander, Pardis C. Sabeti, Hilary K.
  Finucane, Steven K. Reilly, Jacob C. Ulirsch & Ryan Tewhey (32 authors).
  "Functional dissection of complex trait variants at single-nucleotide
  resolution." *Nature* (2026). DOI: 10.1038/s41586-026-10121-6.
  PMID: 41741648. Received 31 Jul 2024; accepted 9 Jan 2026; published /
  version of record 25 Feb 2026.
- **Volume/pages:** none assigned in the publisher "Cite this article"
  entry or PubMed ("Online ahead of print") as checked. Secondary "pages
  1–11" listings are article-length pagination, not journal pagination —
  do not cite as pages without a volume.
- **Wrong/missing in manuscript:** "Saturation mutagenesis (SatMut)" is not
  the title (saturation mutagenesis is one component of the paper); 31
  further authors, exact date and PMID missing. DOI/journal/year correct.
- **Sources checked:** https://www.nature.com/articles/s41586-026-10121-6 ;
  https://pubmed.ncbi.nlm.nih.gov/41741648/

### 17. Siraj et al. data, Zenodo 15297965
- **Verdict:** verified with corrections (identity/title/year/DOI confirmed
  via the *Nature* article's own data reference); **licence wording and full
  creator list unconfirmed** from the primary record.
- **Corrected citation (as far as verified):** Siraj, L., et al. "Functional
  dissection of complex and molecular trait variants at single nucleotide
  resolution." *Zenodo* (2025). DOI: 10.5281/zenodo.15297965. (Dataset title
  differs from the paper title: includes "and molecular", unhyphenated
  "single nucleotide". Deposit is broader than the saturation subset:
  processed MPRA datasets, annotation files, analysis code.)
- **Licence:** manuscript says CC BY-NC 4.0; exact record wording
  **unconfirmed** (DOI fetch returned HTTP 403; not circumvented). A
  secondary source (BEND 2.0 summary) corroborates "Zenodo 15297965 CC
  BY-NC 4.0", consistent with the manuscript but not primary. Do not
  conflate with the bioRxiv preprint's licence. Full creator list, exact
  date and version unconfirmed — do not assume they equal the 32-author
  paper list. Caution: another citing *Nature* article references
  10.5281/zenodo.15297964 for the MPRA data while listing …65 in its
  references, suggesting a possible concept- vs version-DOI distinction —
  unverified; check which DOI is intended.
- **Wrong/missing in manuscript:** "SatMut data" is not the record title;
  exact title, first creator, year (2025) and full DOI missing.
- **Sources checked:** https://www.nature.com/articles/s41586-026-10121-6
  (Data Availability + ref 103); DOI fetch https://doi.org/10.5281/zenodo.15297965
  returned 403.

---

## Drop-in corrected References section (same order, 1–17)

Notes for the author before pasting: ref 7 uses Option A (see above —
confirm intended paper); ref 9 cites arXiv v2 / NeurIPS 2026 (confirm
version relied on); ref 15 is left flagged because it could not be verified;
dataset licences are omitted here because none was confirmed from its
record page (see flag list). Long author lists (refs 1, 16) are shortened
to first author + et al. in Nature style; full lists are in the
per-reference section above.

## References

1. Rafi, A. M. et al. A community effort to optimize sequence-based deep
   learning models of gene regulation. *Nature Biotechnology* 43, 1373–1383
   (2025). DOI: 10.1038/s41587-024-02414-w.
2. Vaishnav, E. D., de Boer, C. G., Molinet, J., Yassour, M., Fan, L.,
   Adiconis, X., Thompson, D. A., Levin, J. Z., Cubillos, F. A. & Regev, A.
   The evolution, evolvability and engineering of gene regulatory DNA.
   *Nature* 603, 455–463 (2022). DOI: 10.1038/s41586-022-04506-6.
3. Shen, Y., Kudla, G. & Oyarzún, D. A. Optimization of regulatory DNA with
   active learning. *Computational and Structural Biotechnology Journal*
   27, 4384–4392 (2025). DOI: 10.1016/j.csbj.2025.09.033.
4. Yang, Z., Su, B., Cao, C. & Wen, J.-R. Regulatory DNA sequence design
   with reinforcement learning. *International Conference on Learning
   Representations (ICLR) 2025*. https://iclr.cc/virtual/2025/poster/30369
5. Sinai, S., Wang, R., Whatley, A., Slocum, S., Locane, E. & Kelsic, E. D.
   AdaLead: a simple and robust adaptive greedy search algorithm for
   sequence design. arXiv:2010.02141 (2020).
6. Taskiran, I. I. et al. Cell-type-directed design of synthetic enhancers.
   *Nature* 626, 212–220 (2024). DOI: 10.1038/s41586-023-06936-2.
7. Lange, R. T., Schaul, T., Chen, Y., Lu, C., Zahavy, T., Dalibard, V. &
   Flennerhag, S. Discovering attention-based genetic algorithms via
   meta-black-box optimization. *Proceedings of the Genetic and
   Evolutionary Computation Conference (GECCO '23)*, 929–937 (ACM, 2023).
   DOI: 10.1145/3583131.3590496. arXiv:2304.03995.
8. Genoria AI Team, Hou, Y., Yang, L., Liu, Y., Tang, W., Yang, Y. & Yang,
   M. EnzymeRSI: a dual-loop recursive self-improvement system for enzyme
   design. arXiv:2611.06321 (2026).
9. Khanna-Reiter, A. & Grimm, D. G. Oracle-budgeted protein design with
   stochastic search and iterative imitation. *Advances in Neural
   Information Processing Systems (NeurIPS) 2026*. arXiv:2605.26690.
10. Rafi, A. M. Random Promoter DREAM Challenge 2022: predicting gene
    expression using millions of random promoter sequences. Version v1.
    *Zenodo* (2023). DOI: 10.5281/zenodo.7395397.
11. Vaishnav, E. D. et al. The evolution, evolvability and engineering of
    gene regulatory DNA. Version v1. *Zenodo* (2022).
    DOI: 10.5281/zenodo.4436477.
12. Gosai, S. J. et al. Machine-guided design of cell-type-targeting
    cis-regulatory elements. *Nature* 634, 1211–1220 (2024).
    DOI: 10.1038/s41586-024-08070-z.
13. Gosai, S. et al. Machine-guided design of cell-type-targeting
    cis-regulatory elements. Version 1.0. *Zenodo* (2023; updated 2024).
    DOI: 10.5281/zenodo.10698013 (record 10698014).
14. Kircher, M., Xiong, C., Martin, B., Schubach, M., Inoue, F., Bell,
    R. J. A., Costello, J. F., Shendure, J. & Ahituv, N. Saturation
    mutagenesis of twenty disease-associated regulatory elements at single
    base-pair resolution. *Nature Communications* 10, 3583 (2019).
    DOI: 10.1038/s41467-019-11526-w.
15. [UNVERIFIED — do not submit as-is] MPRA-MNIST processed saturation
    table. *Zenodo* 17453603. Exact record title, creators, year, version,
    DOI and licence to be transcribed from the record page.
16. Siraj, L. et al. Functional dissection of complex trait variants at
    single-nucleotide resolution. *Nature* (2026).
    DOI: 10.1038/s41586-026-10121-6.
17. Siraj, L. et al. Functional dissection of complex and molecular trait
    variants at single nucleotide resolution. *Zenodo* (2025).
    DOI: 10.5281/zenodo.15297965.

---

## References to remove or flag (cannot be fully verified)

- **Ref 15 (Zenodo 17453603): flag — do not submit until verified.** No
  field (title, creators, year, version, DOI, CC-BY-4.0 licence) could be
  confirmed from the primary record. Either verify it directly on the
  record page in a live browser, or replace the citation with the verified
  Kircher et al. 2019 paper (ref 14) plus a Methods note on the processed
  table actually used. Do not remove silently if the processed table's
  provenance matters for reproducibility — verify instead.
- **Ref 7: flag for author decision** (not removal): two real papers are
  conflated; choose Option A (GECCO '23, arXiv:2304.03995, used above) or
  Option B (ICLR 2023, arXiv:2211.11260) according to which work the
  Introduction sentence actually describes, and cite title/ID/venue
  consistently.
- **Refs 10, 11, 13, 17 licences: flag.** None was confirmed from its
  Zenodo record page (10/11/13: not displayed; 17: record fetch 403,
  secondary corroboration only for CC BY-NC 4.0). The manuscript Methods
  licence statements for these datasets (including "CC BY per OpenAIRE" for
  7395397 and "CC BY-NC 4.0" for 15297965) must be checked against record
  metadata before any public release/redistribution claim. The references
  themselves are real and should be kept.
- **Ref 9 version: flag.** Confirm whether claims rely on arXiv v1 or v2;
  v2 (NeurIPS 2026, new title/authors) softens the performance claims.
- **Ref 4 OpenReview ID: do not add** — unconfirmed from a primary source.
- No reference needs outright removal: 16 of 17 are real and identifiable;
  only ref 15 is unverified in every field, and ref 7 is a fixable
  conflation of two real papers.
