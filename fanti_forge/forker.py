"""gh CLI 整合 — fork + branch + visibility"""
import os
import subprocess


def _run_gh(*args) -> tuple[int, str, str]:
    """執行 gh CLI 並清除 GITHUB_TOKEN env var (避免 keyring 衝突)"""
    env = os.environ.copy()
    env.pop("GITHUB_TOKEN", None)
    env.pop("GH_TOKEN", None)
    result = subprocess.run(
        ["gh", *args], env=env, capture_output=True, text=True
    )
    return result.returncode, result.stdout, result.stderr


def gh_authed() -> bool:
    code, _, _ = _run_gh("auth", "status")
    return code == 0


def fork_repo(upstream: str, clone: bool = False) -> tuple[bool, str]:
    """fork upstream repo。upstream 可以是 owner/repo 或 URL"""
    args = ["repo", "fork", upstream]
    if not clone:
        args.append("--clone=false")
        args.append("--remote=false")
    code, out, err = _run_gh(*args)
    return code == 0, (out or err).strip()


def set_visibility(repo: str, visibility: str = "private") -> tuple[bool, str]:
    """設定 repo 可見性 (private/public)"""
    code, out, err = _run_gh(
        "repo", "edit", repo,
        "--visibility", visibility,
        "--accept-visibility-change-consequences",
    )
    return code == 0, (out or err).strip()
