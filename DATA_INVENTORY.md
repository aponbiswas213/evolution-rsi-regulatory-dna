# Data Inventory — Real MPRA Datasets for Evolution + RSI

**Stage:** 0 (inventory only — nothing downloaded yet)
**Checked:** 2026-12-20. "Verified access" below means the landing page / file listing
was opened and file names, sizes, and MD5s were seen. **No dataset file has been
downloaded yet**, so licences shown on record pages still need confirmation at download
time; paper licence ≠ dataset licence.

Design requirement from Apon (2026-12-20): a **real** dataset, large enough not to run
out, with real-world applicability. All datasets below are real experimental MPRA /
reporter-assay measurements — labels are measured, not simulated.

---

## Priority 1 — Yeast promoters across two media (transfer test)

### 1A. Vaishnav et al. (Nature 2022) — *S. cerevisiae* promoters, complex vs defined medium
- **Source:** "The evolution, evolvability and engineering of gene regulatory DNA,"
  DOI 10.1038/s41586-022-04506-6. Data: Zenodo record 4436477 —
  https://zenodo.org/records/4436477 (landing page opened 2026-12-20; file list verified).
- **Organism/context:** *Saccharomyces cerevisiae*, episomal promoter construct driving
  YFP. Two environments: complex/rich medium (YPD-type) and defined medium lacking
  uracil (SD-Ura-type).
- **Sequence length:** 80 bp random promoter insert (constant flanks in construct).
- **Measured sequences:** ~40M unique promoter sequences in one or both media;
  30,722,376 sequence–environment pairs (complex) and 20,616,659 pairs (defined),
  per MPRA-MNIST README.
- **Label definition:** scalar expression = weighted average of fluorescence sorting
  bins 0–17 (YFP reporter). A bin-weighted fluorescence summary, not direct protein yield.
- **Download route / file sizes (verified listing):** total record 6.5 GB.
  `complex_media_training_data_Glu.txt` 3.6 GB; `defined_media_training_data_SC_Ura.txt`
  2.5 GB; `complex_media_expression.h5` 250.8 MB; `defined_media_expression.h5` 168.3 MB;
  small test files: `Random_testdata_complex_media.txt` 427.2 kB,
  `Random_testdata_defined_media.csv` 2.3 MB, `Native_*.csv` ~0.6 MB each,
  `Drift_*.csv` ~0.45 MB each, `SSWM_*.csv` 0.9–1.5 MB. MD5s listed on record page.
- **Licence:** not displayed in the fetched record text — **confirm on the Zenodo page
  before redistribution**; research use with citation is the norm for this record.
- **Verified access:** ✅ landing page + full file listing with sizes/MD5s (2026-12-20).
  No file downloaded yet.
- **Why it matters:** same sequence design measured in two media → direct medium-transfer
  test (train policy in complex, test in defined, and vice versa). Huge label supply —
  we will not run out. Yeast promoter engineering is directly relevant to biomanufacturing.
- **Risks:** same/near-duplicate sequences across media and across random/native/drift/
  paired-mutation sets; constant flanks can create artificial similarity; episomal
  reporter ≠ chromosomal expression or industrial yield; possible overlap with
  de Boer/DREAM yeast data (check before treating as independent).

### 1B. Random Promoter DREAM Challenge (Rafi et al.) — yeast, one context
- **Source:** DREAM Challenge 2022; paper DOI 10.1038/s41587-024-02414-w.
  Data: Zenodo record 7395397 — https://zenodo.org/records/7395397
  (landing page opened 2026-12-20; file list verified). Also GEO GSE254493.
- **Organism/context:** yeast, 80 bp random DNA cloned upstream of YFP, grown in
  Chardonnay grape must; FACS into 18 bins + sequencing.
- **Sequence length:** 80 bp.
- **Measured sequences:** 6,739,258 random promoters with mean expression (train);
  ~71k designed synthetic promoters in test sets.
- **Label definition:** mean expression per sequence (MAUDE quantification in test file).
- **Download route / file sizes (verified listing):** total 824.8 MB.
  `train_sequences.txt` 805.4 MB; `filtered_test_data_with_MAUDE_expression.txt` 9.2 MB;
  `test_sequences.txt` 8.2 MB; ID archives ≤1.7 MB; `Evaluation.ipynb` 17.5 kB.
  MD5s listed. Processed alternative: MPRA-MNIST `Dream_train.tsv` 610.9 MB
  (Zenodo record 15195607 listing seen in search results).
- **Licence:** not displayed in fetched record text — confirm before redistribution.
- **Verified access:** ✅ landing page + file listing (2026-12-20). No download yet.
- **Why it matters:** one context, standardised benchmark, manageable size, designed
  test sequences exist. Best candidate for the *smallest first campaign* (Stage 1).
- **Risks:** test sequences may derive from extant yeast promoters (competitors were
  barred from external data for this reason); random-train vs designed-test distribution
  shift; grape-must context may not transfer to YPD/SD-Ura; near-duplicates and reverse
  complements must be clustered across splits.

### 1C. de Boer et al. (Nature Biotechnology 2020) — >100M random yeast promoters
- **Source:** "Deciphering eukaryotic gene-regulatory logic with 100 million random
  promoters," DOI 10.1038/s41587-019-0315-8. PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC6954276/
- **Organism/context:** yeast, 80 bp fully random synthetic promoters, YFP reporter.
- **Measured sequences:** >100M. **Label:** expression from sorting/sequencing.
- **Download route / size / licence:** not yet verified at file level.
- **Verified access:** ⚠️ paper located; data files not yet checked.
- **Risks:** likely substantial overlap in design/sequences with Vaishnav and DREAM —
  do not treat as independent evidence until overlap is measured.

## Priority 2 — Human enhancers across cell types (specificity/transfer test)

### 2A. Gosai et al. (Nature 2024) — human CRE MPRA / Malinois
- **Source:** "Machine-guided design of cell-type-targeting cis-regulatory elements,"
  DOI 10.1038/s41586-024-08070-z (article CC BY 4.0). Data: Zenodo record 10698013 —
  https://zenodo.org/records/10698013 (landing page opened 2026-12-20; listing verified).
- **Organism/context:** human episomal MPRA in three cell lines: K562 (erythroid),
  HepG2 (hepatocyte), SK-N-SH (neuroblastoma). Same lab/pipeline for main database.
- **Sequence length:** 200 nt.
- **Measured sequences:** 776,474 sequences in the main database (798,064 oligo records
  in the public table including synthetic/design-cycle sequences — definitions differ
  by processing; verify exact counts from the table itself before use).
- **Label definition:** MPRA regulatory activity per cell line (log2 fold-change style
  activity estimates with standard errors in Supplementary Table S2).
- **Download route / file sizes (verified listing):** total record 72.7 GB (mostly raw
  images — do **not** download whole record). Needed file only:
  `DATA-Table_S2__MPRA_dataset.txt` 280.2 MB. `DATA-MPRA_Datasets.zip` 7.9 GB if needed.
  MD5s listed. Chromosome split used by authors: chr7/13 test (62,582 elements),
  chr19/21/X validation, rest train.
- **Licence:** article CC BY 4.0; dataset record licence not shown in fetched text —
  confirm at download.
- **Verified access:** ✅ landing page + file listing (2026-12-20). No download yet.
- **Why it matters:** same sequences measured in three cell types → cell-type transfer
  and specificity (high in target, low off-target), the gene-therapy-relevant trait.
- **Risks:** genomic sequences overlap by locus/homology/repeats/near-duplicate tiles —
  chromosome/locus-aware splitting required; transformed cell lines ≠ primary tissue;
  episomal MPRA ≠ genomic/vector expression; designed sequences from the authors' design
  cycle must not leak into training when evaluating design.

## Discovery resources (not first-campaign benchmarks)
- **MPRA-MNIST** (processed, standardised): Gosai2024, Rafi2024/DREAM, Vaishnav2024 and
  more; GitHub https://github.com/autosome-imtf/MPRA-MNIST ; Zenodo record 15195607
  (v1, 9.4 GB; later versions larger). Convenient formats, but provenance/split choices
  are someone else's — original sources remain primary citations. Licence per dataset
  still to confirm.
- **MPRA Dataset Collection (MDC):** 12 studies, >150M labelled subsequences
  (bioRxiv 2025.03.11.642630). Useful index; underlying licences/label definitions vary
  by study; duplicate sequences across studies likely.
- **MPRAbase:** 129 experiments, ~17.7M elements, 35 cell types/tissues, 4 organisms.
  Heterogeneous assays — discovery only without heavy curation.

---

## Label-leakage and duplicate risks (apply to every split we make)
1. Exact duplicate sequences across train/validation/test or across contexts.
2. Near-duplicates differing by 1–few bases (paired single-mutation sets are built this way).
3. Reverse complements — effectively related regulatory sequence.
4. Shared constant flanks/barcodes/adapters inflating similarity.
5. Native promoter fragments overlapping random/designed test sequences.
6. Same genomic locus / overlapping tiles / homologous repeats (human CRE data).
7. Designed sequences generated by models trained on the same labels leaking into evaluation.
8. Surrogate oracle trained on full labels, then used to score "new" sequences — circular.
9. Policy updated on the same held-out context later used to claim transfer.
10. Repeated policy-version selection on one test set → adaptive overfitting.
    Mitigation: separate policy-validation split/context from a final untouched test.
11. Label definitions are not interchangeable: fluorescence bin means, MAUDE expression,
    MPRA log2 fold-change, RNA/DNA ratios measure related but different things.

**Split rule for this project:** cluster sequences by similarity (exact, reverse
complement, and near-duplicate) *before* splitting; for human data also split by
chromosome/locus; keep one context (medium/cell type) fully untouched for transfer.

## Recommendation
- **Stage 1 (first campaign): DREAM yeast (1B)** — one context, 80 bp, 6.74M measured
  sequences, 805 MB train file, standard benchmark. Smallest defensible start.
- **Stage 2 (transfer): Vaishnav (1A)** — complex → defined medium policy transfer.
- **Stage 3 (human specificity): Gosai (2A)** — K562/HepG2/SK-N-SH transfer + specificity.
