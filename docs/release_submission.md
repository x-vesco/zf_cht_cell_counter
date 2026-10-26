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
4. Publish the versioned Zenodo dataset containing the existing image, JSON,
   and `_seg.npy` triplets in their train/test/validation splits.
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

## Clean-install example: operator runbook

Run this only after the model commit and versioned example archive exist. It is
an end-to-end release test, not a unit test. Three values must be supplied by the
release owner:

```bash
export MODEL_SHA='<full 40-character Hugging Face commit SHA>'
export EXAMPLE_URL='<versioned Zenodo file URL, not the concept/latest URL>'
export EXAMPLE_SHA256='<SHA-256 of the downloaded archive>'
```

The Zenodo zip expands to `zf_cht_cell_counter_dataset/`. Its directories come
from `dataset_sources.json`, normally `keyence`, `chem_screen`,
`chem_screen_large_files`, and `uw_images`, each with `train`, `test`, and
`validation`. Every published image is copied with `<stem>.json` and
`<stem>_seg.npy`.

### Create the Zenodo zip

The tracked template points at the existing lab split directories. Copy it to
the ignored local configuration and edit only paths that differ on your host:

```bash
export REPO=/path/to/zf_cht_cell_counter
cd "$REPO"
cp dataset_sources_template.json dataset_sources.json
# Edit dataset_sources.json now if the mounted source paths differ.
python scripts/create_zenodo_zip.py dataset_sources.json \
  --output zf_cht_cell_counter_dataset.zip
python -m zipfile -l zf_cht_cell_counter_dataset.zip
```

The command copies only complete image/JSON/`_seg.npy` triplets, produces the
zip, and writes `zf_cht_cell_counter_dataset.zip.sha256`. It deliberately does
not interpret annotations or run model validation. Review the exact archive:

```bash
export ZIP_TEST_ROOT="$(mktemp -d)"
python -m zipfile -e \
  "$REPO/zf_cht_cell_counter_dataset.zip" "$ZIP_TEST_ROOT"
find "$ZIP_TEST_ROOT/zf_cht_cell_counter_dataset" -type f -print | sort
```

The checksum becomes `EXAMPLE_SHA256` in the clean-install test. Keep the
`.sha256` file in the release evidence.

### Create and publish the Zenodo dataset record

1. Sign in to Zenodo and choose **New upload**. Use the Zenodo sandbox first if
   the workflow needs a rehearsal.
2. Upload `zf_cht_cell_counter_dataset.zip`. Choose resource type **Dataset**.
3. Enter the title, creators in the agreed order and with ORCIDs, description,
   version, publication date, keywords, funding, related software/model
   identifiers, and the confirmed data/annotation license.
4. If the DOI must appear in a manuscript or inside release metadata before the
   record is public, use **Get a DOI now** and save the draft. Do not delete a
   draft after reserving its DOI.
5. Set file visibility to public unless an ethical or legal restriction requires
   restricted access or an embargo. The journal submission should describe any
   restriction accurately.
6. Preview the record, download the uploaded zip, compare its SHA-256 with the
   local `.sha256` file, extract it, and inspect its file list again.
7. Publish only after every author/data owner approves the files, metadata,
   license, and visibility. Cite the **version DOI** for reproducibility; retain
   the concept DOI as the link covering all future versions.
8. If the dataset files later change, create a **New version** rather than
   silently replacing the published scientific object.

### 1. Build and inspect the distributions

From a clean software checkout at the intended release commit:

```bash
cd /path/to/zf_cht_cell_counter
rm -rf dist build
python -m pip install --upgrade build
python -m build
python - <<'PY'
from pathlib import Path
from tarfile import open as tar_open
from zipfile import ZipFile

wheel = next(Path("dist").glob("*.whl"))
sdist = next(Path("dist").glob("*.tar.gz"))
print(f"wheel: {wheel}")
with ZipFile(wheel) as archive:
    print("\n".join(archive.namelist()))
print(f"sdist: {sdist}")
with tar_open(sdist) as archive:
    print("\n".join(archive.getnames()))
PY
```

Confirm that the wheel contains the Python package, entry-point metadata, and
license metadata/files; confirm that the source distribution also contains the
README, license, and build configuration. Neither distribution should contain
checkpoints, datasets, lab paths, caches, logs, or generated outputs.

### 2. Create an isolated install outside the checkout

Do not run the acceptance example with the checkout as the current directory.
The following uses an isolated temporary Hugging Face cache so a previous
download cannot hide missing Hub files:

```bash
REPO=/path/to/zf_cht_cell_counter
WHEEL="$(find "$REPO/dist" -maxdepth 1 -name '*.whl' -print -quit)"
TEST_ROOT="$(mktemp -d)"
python -m venv "$TEST_ROOT/venv"
. "$TEST_ROOT/venv/bin/activate"
python -m pip install --upgrade pip

# For CUDA, install the appropriate PyTorch build first using pytorch.org's
# selector. Omit this line for the normal CPU-resolved dependency installation.
python -m pip install "$WHEEL"

cd "$TEST_ROOT"
export HF_HOME="$TEST_ROOT/huggingface"
export ZF_CHT_HF_REVISION="$MODEL_SHA"
unset ZF_CHT_MODEL_ROOT

command -v run_count
run_count --help >/dev/null
python - <<'PY'
from pathlib import Path
import zf_cht_cell_counter

location = Path(zf_cht_cell_counter.__file__).resolve()
print(location)
assert "site-packages" in location.parts, location
PY
```

That final assertion is important: it proves the command imports the installed
wheel rather than the source tree.

### 3. Download and verify the immutable example

```bash
curl --fail --location "$EXAMPLE_URL" -o example.zip
printf '%s  %s\n' "$EXAMPLE_SHA256" example.zip | sha256sum --check -
python -m zipfile -e example.zip .
find zf_cht_cell_counter_dataset -type f -print | sort
```

Confirm that the published archive contains only the intended image, `.json`,
and `_seg.npy` triplets. Scientific output comparison remains a manual release
check against the frozen paper benchmark.

### 4. Run once online with an empty cache

```bash
for DOMAIN in keyence chem_screen; do
  run_count \
    --img_dir "$TEST_ROOT/zf_cht_cell_counter_dataset/$DOMAIN/test" \
    --img_type "$DOMAIN" \
    --mode full \
    --inf_dir "$TEST_ROOT/output-online/$DOMAIN" \
    --batch_size 1 2>&1 | tee "$TEST_ROOT/online-$DOMAIN.log"
done

find "$TEST_ROOT/output-online" -type f -print | sort
find "$HF_HOME/hub" -type f -o -type l | sort
```

Fail the release if this accesses a lab path, asks for Hugging Face
authentication, downloads a revision other than `MODEL_SHA`, or does not
produce a final `*_cellcounts_*.csv`, CHT mask, and stitched output. Compare the
CSV count and mask dimensions manually with the frozen paper benchmark, and
retain the output and log as release evidence.

### 5. Prove cache-only/offline reuse

Do not delete `HF_HOME`; it is the cache populated by the online run. Remove
only the inference output, disable Hub network access, and rerun:

```bash
rm -rf "$TEST_ROOT/output-offline"
export HF_HUB_OFFLINE=1
for DOMAIN in keyence chem_screen; do
  run_count \
    --img_dir "$TEST_ROOT/zf_cht_cell_counter_dataset/$DOMAIN/test" \
    --img_type "$DOMAIN" \
    --mode full \
    --inf_dir "$TEST_ROOT/output-offline/$DOMAIN" \
    --batch_size 1 2>&1 | tee "$TEST_ROOT/offline-$DOMAIN.log"
done
```

Compare the online and offline scientific outputs (not timestamps or log text)
and check both against the frozen benchmark record. After the candidate passes, set
`HF_RELEASE_REVISION` to `MODEL_SHA`, rebuild the wheel, repeat this entire
procedure with `ZF_CHT_HF_REVISION` **unset**, and test a supported CPU
environment plus the stated CUDA environment. That last unoverridden run is the
release acceptance result.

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

Last checked: 2026-10-18.

- [Bioinformatics Advances author guidelines](https://academic.oup.com/bioinformaticsadvances/pages/author-guidelines)
- [Bioinformatics Advances journal page and submission link](https://academic.oup.com/bioinformaticsadvances)
- [OUP manuscript preparation and submission overview](https://academic.oup.com/pages/for-authors/journals/preparing-and-submitting-your-manuscript)
- [Zenodo: create a new upload](https://help.zenodo.org/docs/deposit/create-new-upload/)
- [Zenodo: prepare and manage files](https://help.zenodo.org/docs/deposit/manage-files/)
- [Zenodo: manage dataset versions](https://help.zenodo.org/docs/deposit/manage-versions/)
