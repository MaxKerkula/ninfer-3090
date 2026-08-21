from argparse import Namespace
import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "run_huihui_mtp_sweep",
    ROOT / "tools" / "bench" / "run_huihui_mtp_sweep.py",
)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_resolve_paths_prevents_child_cwd_from_rebasing_outputs(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    args = Namespace(
        serve=Path("build/apps/ninfer-serve.exe"),
        artifact=Path("models/model.ninfer"),
        output=Path("benchmark_results/run"),
    )

    resolved = MODULE.resolve_paths(args)

    assert resolved.serve == tmp_path / "build/apps/ninfer-serve.exe"
    assert resolved.artifact == tmp_path / "models/model.ninfer"
    assert resolved.output == tmp_path / "benchmark_results/run"
    assert all(path.is_absolute() for path in vars(resolved).values())
