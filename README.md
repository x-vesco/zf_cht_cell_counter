# zf_cht_cell_counter

`zf_cht_cell_counter` is a PyTorch command-line tool for segmenting the
caudal hematopoietic tissue (CHT) and counting fluorescent hematopoietic stem
and progenitor cells (HSPCs) in zebrafish images.

> **Release status:** the Python package is being prepared for its first public
> research release. The pretrained files and example-data archive described
> below must be published and pinned before this README is used as a release
> quickstart. No unpublished URL or expected result is presented as working.

## Installation

Python 3.10 or newer is required. In a clean virtual environment, install a
built wheel with:

```bash
python -m pip install zf_cht_cell_counter-1.0.0-py3-none-any.whl
```

The inference dependencies include PyTorch and torchvision. PyTorch wheels are
platform-specific; follow the [PyTorch installation selector](https://pytorch.org/get-started/locally/)
first if a particular CUDA build is required. Inference automatically uses CUDA
when it is available and otherwise uses the CPU. CPU inference is expected to
be slower and must be verified with the public example before release.

ND2 input is optional:

```bash
python -m pip install 'zf_cht_cell_counter[nd2]'
```

Labeling and Cellpose dependencies are not required for pretrained inference:

```bash
python -m pip install 'zf_cht_cell_counter[labelling]'
```

The package dependency ranges describe supported installations; they are not
an exact result-reproduction environment. The current known-working laboratory
environment includes NumPy 2.2.6, pandas 2.3.2, Pillow 11.3.0,
scikit-image 0.25.2, SciPy 1.15.3, PyTorch 2.11.0+cu128, torchvision
0.26.0+cu128, and CUDA toolkit 12.8.1. The Python version and a clean CPU
installation still need to be recorded before release.

## Pretrained models

The tool obtains ordinary PyTorch state dictionaries and their JSON metadata
from `x-vesco/zf_cell_counter` on Hugging Face Hub. Transformers is not used.
Each JSON must be stored beside its corresponding `_ckpt.pth`; a legacy
absolute checkpoint path in a JSON is reduced to the checkpoint filename and
resolved in that same Hub directory.

The intended repository layout is documented in
[`docs/model_repository.md`](docs/model_repository.md). Upload the model files
before release-candidate testing, then test with `ZF_CHT_HF_REVISION` set to the
candidate commit. After that test passes, place the full immutable commit SHA in
`HF_RELEASE_REVISION` in `config/model_setup.py`. Do not publish a release with
that constant unset or against a moving branch.

Configuration environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `ZF_CHT_HF_OWNER` | `x-vesco` | Hugging Face owner |
| `ZF_CHT_HF_REPO` | `zf_cell_counter` | Hugging Face model repository |
| `ZF_CHT_HF_REVISION` | unset | Commit SHA/tag used for every download |
| `ZF_CHT_MODEL_ROOT` | unset | Optional untracked local/lab mirror checked before the Hub |

By default there is no project-specific model directory: `hf_hub_download`
stores and reuses artifacts in Hugging Face's standard device cache (normally
under `~/.cache/huggingface/hub`, or the location selected by Hugging Face cache
environment variables). Model files are not installed in the wheel and should
not be committed to this source repository. After a successful online run,
setting `HF_HUB_OFFLINE=1` allows an offline run when every required file is
cached. Public pretrained inference should not require authentication.

For lab machines that already have the same repository-relative model tree on a
shared disk, set `ZF_CHT_MODEL_ROOT` to that directory. For a temporary mirror
inside a checkout, use the ignored `local_models/` directory, for example:

```bash
export ZF_CHT_MODEL_ROOT="$PWD/local_models"
```

Do not copy the Hugging Face cache into the Git repository.

The software-release and journal-submission sequence is documented in
[`docs/release_submission.md`](docs/release_submission.md), including a
copy-paste [clean-install operator runbook](docs/release_submission.md#clean-install-example-operator-runbook)
for building the wheel, using a fresh model cache, running outside the source
tree, and proving offline cache reuse.

## Public Zenodo dataset and example (release requirement)

Archive the redistribution-cleared data at Zenodo. Keep the existing train,
test, and validation assignments. The archive is created directly from the
existing split directories listed in `dataset_sources.json`; it does not
recreate or reorganize the source dataset on the lab filesystem. Within every
split, each source image is copied beside its LabelMe CHT JSON and HSPC instance
map using the same basename:

```text
zf_cht_cell_counter_dataset/
├── keyence/
│   ├── train/
│   │   ├── sample_001.tif
│   │   ├── sample_001.json
│   │   └── sample_001_seg.npy
│   ├── test/
│   └── validation/
├── chem_screen/
    ├── train/
    ├── test/
    └── validation/
├── chem_screen_large_files/
│   ├── train/
│   ├── test/
│   └── validation/
└── uw_images/
    ├── train/
    ├── test/
    └── validation/
```

Images may be `.png`, `.tif`, or `.tiff`; `sample_001.json` is the CHT
annotation and `sample_001_seg.npy` is the HSPC instance map. The archive tool
only checks that all three files exist. It does not inspect annotations or run
models.

Copy the tracked template to the ignored local configuration, adjust paths if
needed, and create the zip from the repository root:

```bash
cp dataset_sources_template.json dataset_sources.json
python scripts/create_zenodo_zip.py dataset_sources.json
```

The complete commands for reviewing the payload, creating and checksumming the
zip, testing a fresh extraction, filling the Zenodo record, and publishing a
version are in the [Zenodo zip and deposit runbook](docs/release_submission.md#create-the-zenodo-zip).

Once the DOI exists, replace the placeholders below with the immutable
versioned file URL and SHA-256 digest:

```bash
curl -L '<ZENODO_VERSIONED_ARCHIVE_URL>' -o zf_cht_cell_counter_dataset.zip
echo '<ARCHIVE_SHA256>  zf_cht_cell_counter_dataset.zip' | sha256sum --check -
unzip zf_cht_cell_counter_dataset.zip
find zf_cht_cell_counter_dataset -type f | sort
```

Do not use a Zenodo concept/latest URL for the regression example because its
contents can change.

### Minimal publication sequence

1. Create the dataset zip with `scripts/create_zenodo_zip.py`, inspect its file
   list, and confirm redistribution rights for every included file.
2. Upload the JSON/checkpoint pairs to Hugging Face, run one real Keyence and
   one real chem-screen example, and pin the tested full Hub commit SHA.
3. Upload the dataset zip to a Zenodo draft, add authors, ORCIDs, funding,
   description, keywords, and the dataset license, then publish a version DOI.
4. Build and install the wheel in a clean environment outside this checkout;
   rerun the examples online and from the populated offline Hub cache.
5. Replace all README placeholders, create the software tag/release, archive
   that release, and put the software, model, and dataset identifiers in the
   manuscript's availability statements.
6. Verify the current Bioinformatics Advances author instructions, obtain all
   co-author approvals, and submit the manuscript and supplement.

The expanded checklist is in
[`docs/release_submission.md`](docs/release_submission.md).

From a directory outside this source repository, run:

```bash
export ZF_CHT_HF_REVISION='<TESTED_HUGGING_FACE_COMMIT_SHA>'
run_count \
  --img_dir "$PWD/zf_cht_cell_counter_dataset/keyence/test" \
  --img_type keyence \
  --mode full \
  --inf_dir "$PWD/zf_cht_cell_counter_output" \
  --batch_size 1
```

This command must be executed against the real model before release. Compare
its result manually with the frozen paper benchmark; a mocked download or
random model is not a scientific acceptance test.

## Inputs and preprocessing

Supported model-input suffixes are `.png`, `.tif`, `.tiff`, `.jpg`, `.jpeg`,
`.nd2`, and `.npy`. Derived files such as `*_mask.png`, `*_seg.npy`,
`*_probs.npy`, and `*_weight.npy` are excluded from input discovery.

The pretrained model JSON controls the architecture, color/channel conversion,
augmentation-compatible normalization, training dimension, segmentation
threshold, and relevant cell-area measurements. Do not override these values
unless intentionally evaluating a scientifically different configuration.

The existing model families target Runx1-mCherry images:

- `keyence`: images resembling the laboratory's 640×480 Keyence acquisition.
- `chem_screen`: larger chemical-screen images (approximately 1806×1753 in the
  training material, with substantial variation and black background).
- `combined`: mixed-source HSPC model with CHT routing based on image size.
- `self_trained`: explicit local training/bundle JSON supplied with
  `--json_path`.

Applicability to other reporters, microscopes, bit depths, orientations, or
biological conditions has not been established and must be treated as a model
limitation rather than assumed.

For two-channel ND2 data, `--nd2_rgb_index GR` maps channel 0 to green and
channel 1 to red. `--cht_nd2_chan` defaults to `R`; `--hspc_nd2_chan` defaults
to `G`. Verify acquisition channel order rather than relying on these defaults.

## Outputs

`--mode tail` writes a CHT `*_mask.png` beside each copied inference image.
`--mode full` additionally creates CHT-aligned patches, HSPC probability maps,
stitched outputs, and a dated cell-count CSV under `--inf_dir`. Intermediate
crop files are optional; use `run_count --help` for the current switches.

The final count is obtained by thresholding the HSPC probability output using
the threshold stored in model metadata and applying the package's instance
segmentation/postprocessing. It is not a raw count of positive pixels.

## Training and development

`train_count` and `sweep_train_splits` are research/development interfaces and
are not required to run pretrained inference. Exact experiment reproduction
should use a separately archived environment specification rather than copying
the complete laboratory `pip list` into runtime dependencies.

Users who want to annotate and fine-tune on their own images should first read
the [annotation and fine-tuning roadmap](docs/annotation_workflow.md). It
describes the current file contract, a safe annotation protocol, quality
control, dataset splitting, and the remaining product work needed before the
training interface should be advertised as a supported end-user workflow.

## Troubleshooting

- **Hub 404:** confirm that all paths in `docs/model_repository.md` have been
  uploaded and that `ZF_CHT_HF_REVISION` names the commit containing them.
- **Offline error:** first populate the exact revision online, then retry with
  the same cache and `HF_HUB_OFFLINE=1`.
- **CUDA out of memory:** start with `--batch_size 1`. CPU fallback is automatic
  when CUDA is unavailable.
- **Wrong ND2 colors:** check channel acquisition order and `--nd2_rgb_index`.
- **No input images:** ensure names do not use reserved derived suffixes such as
  `_mask`, `_seg`, `_probs`, or `_weight`.

## License and citation

The source code is provided under the MIT License; see [`LICENSE`](LICENSE).
Pretrained weights and example data must each declare their own redistribution
license in their respective public archives before release.

Citation metadata will be added when the software/archive DOI and manuscript
details exist. Until then, cite the repository URL and the exact software
version/commit, model repository commit, and example archive version. Manuscript
consistency has not yet been verified because no manuscript is included here.
