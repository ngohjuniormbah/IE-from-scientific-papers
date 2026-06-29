# IE-survey datasets - download report

_Generated 2026-06-20T16:49:00+00:00 - output root: `/home/iamadeveloper/Downloads/download_datasets/ie_survey_datasets`_

| Status | Track | Dataset | Where / next step |
|---|---|---|---|
| DONE | KIE | ACL-RD-TEC 1.0 (terminology, computational linguistics) | cloned to ie_survey_datasets/acl_rd_tec_1 |
| DONE | KIE | ACL-RD-TEC 2.0 (QasemiZadeh & Schumann 2016, 300 annotated abstracts) | cloned to ie_survey_datasets/acl_rd_tec_2 |
| DONE | KIE | Typed Entity & Relation Recognition - RANIS (Tateisi et al. 2016, EN 400 abstracts) | cloned to ie_survey_datasets/ranis (data under ranis/EN/data) |
| DONE | KIE | ScienceIE / SemEval-2017 Task 10 (500 passages: Task/Process/Material) | cloned to ie_survey_datasets/scienceie |
| DONE | KIE | Sonal-Gupta FTD dataset (focus / technique / domain, 462-475 ACL abstracts) | saved 732,499 bytes to ie_survey_datasets/sonal_gupta/FTDDataset_v1.txt |
| DONE | ME | ARCTIC - two-layer CRF metadata set (Souza et al. 2014) | cloned to ie_survey_datasets/arctic |
| DONE | ME | ParsCit training data (contains CORA-Reference + CiteSeer in CRF++ format) | cloned to ie_survey_datasets/parscit (data under parscit/crfpp/traindata) |
| ACTION NEEDED | KIE | ART / CoreSC corpus (SAPIENTA, 225-265 chemistry+biochem papers) | open https://research.aber.ac.uk/en/datasets/the-art-corpus/ / contact: Maria Liakata - m.liakata@warwick.ac.uk (all 265 papers on request) |
| ACTION NEEDED | KIE | Dr. Inventor corpus (41 computer-graphics papers, sentence-level CoreSC-style) | open http://sempub.taln.upf.edu/dricorpus / contact: TALN-UPF - on-demand download form on the dricorpus page |
| ACTION NEEDED | KIE | MAZEA - Multi-label Argumentative Zoning, English Abstracts (Dayrell et al. 2012) | open http://www.nilc.icmc.usp.br/mazea-web/ |
| ACTION NEEDED | ME | CORA Header + Reference (original McCallum distribution) | open https://people.cs.umass.edu/~mccallum/data.html |
| ACTION NEEDED | ME | FLUX-CiM (CS / Health Sci / Social Sci citation sets, Cortez et al. 2007/2009) | open https://homepages.dcc.ufmg.br/~mirella/ / contact: Cortez / Goncalves et al. (UFMG / UFAM) - request via the authors' lab pages |
| ACTION NEEDED | ME | UMass Citation Field Extraction (Anzaroot & McCallum 2013) | open https://sites.google.com/a/iesl.cs.umass.edu/home/data/umasscitationfield |

## What still needs a human

- **ART / CoreSC corpus**: email m.liakata@warwick.ac.uk to receive the tarball.
- **Dr. Inventor**: fill the request form at http://sempub.taln.upf.edu/dricorpus
- **FLUX-CiM**: not publicly mirrored - request from the original authors, or substitute CORA/UMass.
- **CORA / UMass / MAZEA**: direct-from-source pages (links above); CORA is also covered by the ParsCit clone.
- **ScienceIE raw labels**: drop the brat zips from https://scienceie.github.io/resources.html into `scienceie/data/`.