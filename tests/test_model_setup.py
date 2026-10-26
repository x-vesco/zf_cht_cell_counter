import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from zf_cht_cell_counter.config.model_setup import get_cached_file, load_model


class ModelFileResolutionTests(unittest.TestCase):
    def test_revision_environment_is_read_at_download_time(self):
        calls = []

        def fake_download(**kwargs):
            calls.append(kwargs)
            return "/tmp/hf-cache/snapshots/runtime/models/keyence/model.json"

        fake_hub = types.SimpleNamespace(hf_hub_download=fake_download)
        with patch.dict(sys.modules, {"huggingface_hub": fake_hub}), patch.dict(
            "os.environ", {"ZF_CHT_HF_REVISION": "runtime-sha"}, clear=False
        ):
            get_cached_file(
                "models/keyence/model.json",
                model_root=None,
                hf_id="owner",
                hf_repo="repo",
            )

        self.assertEqual(calls[0]["revision"], "runtime-sha")

    def test_no_local_mirror_uses_hugging_face_cache(self):
        calls = []

        def fake_download(**kwargs):
            calls.append(kwargs)
            return "/tmp/hf-cache/snapshots/abc/models/keyence/model.json"

        fake_hub = types.SimpleNamespace(hf_hub_download=fake_download)
        with patch.dict(sys.modules, {"huggingface_hub": fake_hub}):
            result = get_cached_file(
                "models/keyence/model.json",
                model_root=None,
                hf_id="owner",
                hf_repo="repo",
                revision="abc123",
            )

        self.assertEqual(calls[0]["filename"], "models/keyence/model.json")
        self.assertEqual(len(calls), 1)
        self.assertEqual(
            result.as_posix(),
            "/tmp/hf-cache/snapshots/abc/models/keyence/model.json",
        )

    def test_hub_relative_path_and_revision_are_preserved(self):
        calls = []

        def fake_download(**kwargs):
            calls.append(kwargs)
            return "/tmp/hf-cache/snapshots/abc/models/keyence/model.json"

        fake_hub = types.SimpleNamespace(hf_hub_download=fake_download)
        with tempfile.TemporaryDirectory() as model_root, patch.dict(
            sys.modules, {"huggingface_hub": fake_hub}
        ):
            result = get_cached_file(
                "models/keyence/model.json",
                model_root=model_root,
                hf_id="owner",
                hf_repo="repo",
                revision="abc123",
            )

        self.assertEqual(
            calls,
            [
                {
                    "repo_id": "owner/repo",
                    "filename": "models/keyence/model.json",
                    "revision": "abc123",
                }
            ],
        )
        self.assertEqual(result.name, "model.json")

    def test_model_json_uses_sibling_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model_json = root / "model.json"
            checkpoint = root / "trained_ckpt.pth"
            checkpoint.touch()
            model_json.write_text(
                json.dumps(
                    {
                        "best_model_path": "/obsolete/lab/path/trained_ckpt.pth",
                        "architecture": "Unet",
                        "aug_type": "original",
                        "rgb_to_grey": "pick_red",
                        "train_dim": 640,
                        "best_threshold": 0.5,
                    }
                ),
                encoding="utf-8",
            )

            meta = load_model(
                model_path=model_json,
                kind="cht",
                name="cht_model",
                model_root=root / "mirror",
                hf_id="owner",
                hf_repo="repo",
            )

        self.assertEqual(meta.checkpoint_path, checkpoint.resolve())
        self.assertEqual(meta.architecture, "Unet")
        self.assertEqual(meta.rgb_to_grey, "pick_red")

    def test_model_checkpoint_uses_same_explicit_revision(self):
        calls = []

        def fake_download(**kwargs):
            calls.append(kwargs)
            return f"/tmp/hf-cache/snapshots/pinned/{kwargs['filename']}"

        fake_hub = types.SimpleNamespace(hf_hub_download=fake_download)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            sys.modules, {"huggingface_hub": fake_hub}
        ):
            model_json = Path(tmp) / "model.json"
            model_json.write_text(
                json.dumps(
                    {
                        "best_model_path": "models/keyence/cht/model_ckpt.pth",
                        "architecture": "Unet",
                        "aug_type": "original",
                        "rgb_to_grey": "pick_red",
                        "train_dim": 640,
                        "best_threshold": 0.5,
                    }
                ),
                encoding="utf-8",
            )

            meta = load_model(
                model_path=model_json,
                kind="cht",
                name="cht_model",
                model_root=None,
                hf_id="owner",
                hf_repo="repo",
                revision="full-model-sha",
            )

        self.assertEqual(calls[0]["filename"], "models/keyence/cht/model_ckpt.pth")
        self.assertEqual(calls[0]["revision"], "full-model-sha")
        self.assertEqual(
            meta.checkpoint_path.as_posix(),
            "/tmp/hf-cache/snapshots/pinned/models/keyence/cht/model_ckpt.pth",
        )

    def test_model_json_requires_checkpoint_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            model_json = Path(tmp) / "model.json"
            model_json.write_text(
                json.dumps(
                    {
                        "architecture": "Unet",
                        "aug_type": "original",
                        "rgb_to_grey": "pick_red",
                        "train_dim": 640,
                        "best_threshold": 0.5,
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                KeyError, "missing best_model_path or model_path"
            ):
                load_model(
                    model_path=model_json,
                    kind="cht",
                    name="cht_model",
                    model_root=None,
                    hf_id="owner",
                    hf_repo="repo",
                )


if __name__ == "__main__":
    unittest.main()
