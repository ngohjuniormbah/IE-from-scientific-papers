# Datasets in *Information Extraction from Scientific Articles: A Survey*
### Nasar, Jaffry & Malik (2018), *Scientometrics* — complete dataset inventory

The survey organises information extraction into two tracks: **Metadata Extraction (ME)** —
titles, authors, affiliations, citation fields — and **Key-Insights Extraction (KIE)** —
sentence- and phrase-level scientific concepts. Below is every dataset the paper names,
with its *current* (2025+) location and how to obtain it. The companion script
`download_datasets.py` auto-fetches everything marked **Auto** and writes a status report.

> **One trap worth knowing:** the survey's "CORA" is the *bibliographic metadata-extraction*
> set (CORA-Header / CORA-Reference). It is **not** the famous 2,708-node CORA citation-network
> graph used in GNN papers. A naive search returns the wrong one.

---

## Metadata Extraction (ME)

| Dataset | What it is | Status | How to get it |
|---|---|---|---|
| **CORA Header / Reference** | 935 header records (15 fields) + 500 references (13 fields); the canonical ME benchmark | Auto (via ParsCit) / Manual | ParsCit clone ships it in CRF++ form; original at `people.cs.umass.edu/~mccallum/data.html` |
| **ParsCit train data** | CRF++ training data incl. CORA + CiteSeer reference sets (Councill 2008) | **Auto** | `git clone https://github.com/knmnyn/ParsCit` → `crfpp/traindata` |
| **UMass Citation Field Extraction** | ~1,829 hierarchically-labelled arXiv citation strings (Anzaroot & McCallum 2013) | Manual | Moved to `sites.google.com/a/iesl.cs.umass.edu/home/data/umasscitationfield`; also inside GROBID |
| **ARCTIC** | 100-paper two-layer-CRF header set (Souza et al. 2014) | **Auto** | `git clone https://github.com/alansouzati/artic-poc` |
| **FLUX-CiM (CS / HS / SS)** | 300 CS + 2000 HS + SS citation strings (Cortez et al. 2007/2009) | Request | Not publicly mirrored — request from authors, or substitute CORA/UMass for the demo |

## Key-Insights Extraction (KIE)

| Dataset | What it is | Status | How to get it |
|---|---|---|---|
| **Sonal-Gupta (FTD)** | ~462–475 ACL abstracts, focus/technique/domain | **Auto** | `nlp.stanford.edu/pubs/FTDDataset_v1.txt` (single file) |
| **ScienceIE / SemEval-2017 T10** | 500 passages, Task/Process/Material | **Auto** + zip | `git clone https://github.com/UKPLab/semeval2017-scienceie`; raw brat zips at `scienceie.github.io/resources.html` |
| **ACL-RD-TEC 1.0** | annotated CL terminology | **Auto** | `git clone https://github.com/languagerecipes/the-acl-rd-tec` |
| **ACL-RD-TEC 2.0** | 300 annotated abstracts, 7 entity types (QasemiZadeh & Schumann 2016) | **Auto** | `git clone https://github.com/languagerecipes/acl-rd-tec-2.0` |
| **Typed Entity Recognition (RANIS)** | 400 EN abstracts (250 ACL + 150 SemEval-2010), Tateisi et al. 2016 | **Auto** | `git clone https://github.com/mynlp/ranis` → `EN/data` |
| **Dr. Inventor** | 41 computer-graphics papers, sentence-level CoreSC-style | Request | On-demand form at `sempub.taln.upf.edu/dricorpus` |
| **ART / CoreSC (SAPIENTA)** | 225–265 chemistry/biochem papers, 11 CoreSC labels | Request | Email **m.liakata@warwick.ac.uk**; info at `research.aber.ac.uk/en/datasets/the-art-corpus/` |
| **MAZEA** | 645 PE + 690 LH abstracts, multi-label argumentative zoning (Dayrell 2012) | Manual | `nilc.icmc.usp.br/mazea-web/` |

---

## Summary

- **13 datasets** named across both tracks.
- **7 auto-downloadable** today via the script (ParsCit→CORA, ARCTIC, Sonal-Gupta, ScienceIE, ACL-RD-TEC ×2, RANIS).
- **3 request-only** (a human emails/forms for access): ART/CoreSC, Dr. Inventor, FLUX-CiM.
- **3 direct-from-source** pages (CORA original, UMass, MAZEA) — CORA is also covered by the ParsCit auto-clone, so in practice only UMass and MAZEA need a manual click.

**To run:** `python download_datasets.py --out ./ie_survey_datasets`
It produces `MANIFEST.json` (machine-readable) and `download_report.md` (a status table you can paste straight into your Monday update).
