# Release and Bioinformatics Advances submission checklist

This checklist targets **Bioinformatics Advances** (Oxford University Press),
not the separate journal *Advances in Bioinformatics*. Recheck the official
author guidelines immediately before submission because journal requirements
can change.

## Where the Hugging Face SHA goes

This project currently uses one Hugging Face model repository, so one full
repository commit SHA pins the JSON, geometry, and checkpoint files together.

Use the SHA in two stages:

1. **Candidate verification:** do not edit code yet. Run the clean-install test
   with:

   ```bash
   export ZF_CHT_HF_REVISION='<full candidate commit SHA>'
   run_count ...
   ```

2. **Public release default:** after CPU/GPU and example-output verification
   passes, set this constant in
   `src/zf_cht_cell_counter/config/model_setup.py`:

   ```python
   HF_RELEASE_REVISION: Optional[str] = "<full tested commit SHA>"
   ```

   Commit the pin and run the same clean-install test with
   `ZF_CHT_HF_REVISION` unset. The environment variable remains an intentional
   override for testing a different model revision.

Also record the same model SHA in the GitHub release notes, model card, Zenodo
example manifest, and manuscript availability statement. Do not use a short SHA,
branch name, or mutable `main` reference as the scientific identity.

The software repository has a separate Git commit/tag. Record both identities:

- software: GitHub tag and full Git commit;
- models: Hugging Face repository and full commit SHA;
- example/data: versioned Zenodo DOI and file checksums.

## Gate 1: finish the public software release

Do not submit the manuscript until a person can complete the following without
access to lab paths or this source checkout:

1. Upload all model JSON, geometry, and `_ckpt.pth` files using the documented
   Hugging Face layout.
2. Verify file licenses and publish a model card describing provenance,
   intended use, preprocessing, validation domains, and limitations.
3. Pin `HF_RELEASE_REVISION` as described above.
4. Publish a versioned Zenodo example containing a redistribution-cleared input
   and expected-output manifest.
5. Build both wheel and source distribution and inspect their contents.
6. Install the wheel in a new environment from outside the repository.
7. Run the documented example with an empty Hugging Face cache, then rerun with
   `HF_HUB_OFFLINE=1`.
8. Check the expected cell count, mask dimensions, output schema, model SHA, and
   checksums.
9. Run on CPU and on the documented CUDA configuration; report unavailable
   hardware honestly rather than marking it passed.
10. Create a signed or annotated Git tag and GitHub release for exactly the
    tested software commit. Archive that release in Zenodo and obtain a DOI.

The repository README must contain only commands and URLs that work in this
released state. Replace every release placeholder before tagging.

## Gate 2: freeze the evidence behind the paper

1. Freeze the evaluation dataset and split definitions; prevent tuning on the
   held-out test set.
2. Record dataset provenance, inclusion/exclusion criteria, annotation protocol,
   annotator agreement, and redistribution restrictions.
3. Reproduce every manuscript number from scripted analysis and retain the
   output tables used to populate the paper.
4. Compare against relevant state-of-the-art methods on real biological data.
5. Report performance separately for Keyence, chem-screen, combined, and any
   out-of-domain data rather than only an aggregate score.
6. Document failure cases, user intervention, runtime, hardware, and uncertainty.
7. Archive the exact environment used for the paper separately from the package's
   supported dependency ranges.

The journal's bioimage-informatics/software scope emphasizes biological
applicability and comparison with existing methods. A straightforward use of an
established architecture without a demonstrated methodological or software
advance may not satisfy the editorial novelty threshold; address that argument
explicitly in the manuscript and cover letter.

## Gate 3: prepare the manuscript package

An Application Note is likely the most relevant article type if the main
contribution is an openly accessible software system. Under the current
Bioinformatics Advances guidance, confirm immediately before submission:

- maximum 4 pages;
- abstract no longer than 200 words;
- no more than 5 keywords;
- no more than 15 references;
- no more than 3 figures or tables;
- required manuscript sections: Abstract, text, and References.

Prepare:

1. Manuscript PDF using the current OUP instructions/template.
2. Title containing the application name and a clear biological purpose.
3. Concise use case demonstrating installation, input, execution, and
   interpretable output.
4. Availability statement with stable GitHub, software Zenodo DOI, Hugging Face
   repository plus commit, and example/data Zenodo DOI.
5. Required data availability statement, including access restrictions where
   ethical or legal limits apply.
6. Code, software, model, data, and example citations in the references.
7. Funding, acknowledgements, author contributions, conflicts of interest, and
   permissions for reused material.
8. Supplementary methods/results needed to reproduce training and benchmarking.
9. Cover letter stating fit to Bioimage Informatics/Software, novelty, user
   community, real biological validation, and availability.
10. Disclosure of AI/LLM assistance in the cover letter and Methods or
    Acknowledgements when required by the journal's current policy.
11. Confirm the open-access charge or a qualifying institutional Read and
    Publish agreement with the corresponding author's institution.

The manuscript is not present in this repository, so manuscript-to-code and
manuscript-to-result consistency must be checked separately before submission.

## Gate 4: submit

1. Read the current Bioinformatics Advances author guidelines once more.
2. Confirm the article type and page/figure/reference limits in the live system.
3. Open the journal's online submission link from its official OUP page and
   create or sign into the submission account.
4. Enter title, abstract, keywords, author order, affiliations, corresponding
   author, ORCID identifiers, funding, and suggested/excluded reviewers as
   requested.
5. Choose the most appropriate subject category, likely Bioimage Informatics or
   Software.
6. Upload the manuscript and required supplementary files; verify the generated
   submission PDF carefully.
7. Complete open-access, ethics, data/code availability, conflicts, permissions,
   and AI-use declarations accurately.
8. Obtain approval from every author and submit only after all stable URLs are
   public and resolve without authentication.
9. Save the manuscript ID and the exact submitted files.

If using a bioRxiv transfer, initiate it from the bioRxiv Author Area, select
Bioinformatics Advances, then follow the emailed link to answer the additional
journal questions and approve the submission. Do not submit the same manuscript
to another journal simultaneously.

## Revision and post-acceptance

For a revision, preserve each reviewer comment, give a point-by-point response,
identify manuscript/code changes, rerun affected analyses, and publish a new
software/model release if behavior changed. Do not silently change scientific
outputs under an existing release tag.

After acceptance, verify proofs, update the Zenodo/GitHub citation metadata with
the article DOI, update any bioRxiv record, and retain the public artifacts for
the period required by the journal and your institutional policies.

## Official sources

Last checked: 2026-10-17.

- [Bioinformatics Advances author guidelines](https://academic.oup.com/bioinformaticsadvances/pages/author-guidelines)
- [Bioinformatics Advances journal page and submission link](https://academic.oup.com/bioinformaticsadvances)
- [OUP manuscript preparation and submission overview](https://academic.oup.com/pages/for-authors/journals/preparing-and-submitting-your-manuscript)
