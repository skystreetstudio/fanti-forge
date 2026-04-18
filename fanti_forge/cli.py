"""CLI 入口 — ft 黑話指令"""
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .converter import Converter
from .decoder import decode_file
from .dict_manager import add_to_user, load_merged, load_user, remove_from_user
from .forker import fork_repo, gh_authed, set_visibility
from .jsx_patterns import apply_patterns, collect_missing
from .reporter import format_convert_report, format_scan_report
from .scanner import scan_dir, should_skip

console = Console()

DEFAULT_EXTS = {".tsx", ".ts", ".jsx", ".js", ".vue", ".md"}


def _banner():
    console.print(
        f"[bold yellow]繁體熔爐[/bold yellow] [dim]· fanti-forge v{__version__}[/dim]",
    )


@click.group()
@click.version_option(__version__, prog_name="fanti-forge")
def cli():
    """繁體熔爐 — 一鍵繁中救援艦"""
    pass


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--ext", multiple=True, help="要掃描的副檔名 (可多次)")
def scan(path: Path, ext: tuple[str]):
    """掃描目錄找出簡中殘留 + \\uXXXX escape"""
    _banner()
    exts = set(ext) if ext else DEFAULT_EXTS
    if not path.is_dir():
        console.print(f"[red]錯誤: {path} 不是目錄[/red]")
        sys.exit(1)
    console.print(f"[dim]掃描中: {path} (副檔名: {exts})[/dim]")
    stats = scan_dir(path, exts)
    console.print(format_scan_report(stats))


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--profile", default="s2twp", help="OpenCC profile (預設 s2twp)")
@click.option("--no-decode", is_flag=True, help="跳過 \\uXXXX 解碼")
@click.option("--no-patterns", is_flag=True, help="跳過 JSX patterns 翻譯")
@click.option("--ext", multiple=True, help="要處理的副檔名 (可多次)")
def convert(
    path: Path, profile: str, no_decode: bool, no_patterns: bool, ext: tuple[str]
):
    """就地繁化: 解碼 escape + OpenCC + JSX patterns"""
    _banner()
    exts = set(ext) if ext else DEFAULT_EXTS
    cc = Converter(profile)
    dict_ = load_merged()

    files_escaped = 0
    total_escapes = 0
    files_changed = 0
    total_diffs = 0

    targets = [path] if path.is_file() else [
        p for p in path.rglob("*")
        if p.is_file() and p.suffix in exts and not should_skip(p)
    ]

    with console.status(f"[bold green]轉換中...[/bold green] ({len(targets)} 檔)"):
        for p in targets:
            try:
                src = p.read_text(encoding="utf-8")
            except Exception:
                continue
            original = src

            if not no_decode:
                n, changed = decode_file(p)
                if changed:
                    files_escaped += 1
                    total_escapes += n
                    src = p.read_text(encoding="utf-8")

            if not no_patterns and p.suffix in {".tsx", ".ts", ".jsx", ".js"}:
                after_patterns = apply_patterns(src, dict_)
                if after_patterns != src:
                    p.write_text(after_patterns, encoding="utf-8")
                    src = after_patterns

            converted = cc.convert(src)
            if converted != src:
                p.write_text(converted, encoding="utf-8")
                src = converted

            if src != original:
                files_changed += 1
                diff_lines = sum(
                    1
                    for a, b in zip(original.splitlines(), src.splitlines())
                    if a != b
                )
                total_diffs += diff_lines

    console.print(
        format_convert_report(files_changed, total_diffs, files_escaped, total_escapes)
    )


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def decode(path: Path):
    """只解碼 \\uXXXX escape,不轉簡繁"""
    _banner()
    if path.is_file():
        n, changed = decode_file(path)
        console.print(f"[green]解碼完成:[/green] {n} 個 escape → {path.name}")
    else:
        total = 0
        files = 0
        for p in path.rglob("*"):
            if not p.is_file() or should_skip(p):
                continue
            if p.suffix not in DEFAULT_EXTS:
                continue
            try:
                n, changed = decode_file(p)
                if changed:
                    files += 1
                    total += n
            except Exception:
                continue
        console.print(
            f"[green]解碼完成:[/green] {total} 個 escape / {files} 檔"
        )


@cli.command()
@click.argument("repo")
@click.option("--branch", default="zh-tw", help="建立的繁中分支名 (預設 zh-tw)")
@click.option(
    "--visibility", type=click.Choice(["private", "public"]), default="private"
)
def fork(repo: str, branch: str, visibility: str):
    """fork 上游 repo + 設可見性 (需要 gh CLI)"""
    _banner()
    if not gh_authed():
        console.print("[red]錯誤: gh CLI 未登入。執行 gh auth login[/red]")
        sys.exit(1)
    ok, result = fork_repo(repo)
    if not ok:
        console.print(f"[red]fork 失敗:[/red] {result}")
        sys.exit(1)
    console.print(f"[green]fork OK:[/green] {result}")

    # 從 fork URL 取出 owner/repo
    fork_repo_name = result.rstrip("/").split("github.com/")[-1]
    if visibility == "private":
        ok2, _ = set_visibility(fork_repo_name, "private")
        if ok2:
            console.print(f"[green]已設為 PRIVATE:[/green] {fork_repo_name}")


@cli.group()
def dict():
    """字典管理"""
    pass


@dict.command("add")
@click.argument("en")
@click.argument("zh")
def dict_add(en: str, zh: str):
    """新增術語: ft dict add "Workspace" "工作區" """
    add_to_user(en, zh)
    console.print(f"[green]已新增:[/green] {en} → {zh}")


@dict.command("remove")
@click.argument("en")
def dict_remove(en: str):
    """移除術語: ft dict remove "Workspace" """
    ok = remove_from_user(en)
    if ok:
        console.print(f"[green]已移除:[/green] {en}")
    else:
        console.print(f"[yellow]找不到:[/yellow] {en}")


@dict.command("show")
@click.option("--user-only", is_flag=True, help="只列使用者字典")
def dict_show(user_only: bool):
    """列出字典"""
    d = load_user() if user_only else load_merged()
    table = Table(title=f"字典 ({len(d)} 條)")
    table.add_column("EN", style="cyan")
    table.add_column("繁中", style="green")
    for k, v in list(d.items())[:50]:
        table.add_row(k, v)
    console.print(table)
    if len(d) > 50:
        console.print(f"[dim]... 省略 {len(d) - 50} 條,加 --user-only 看自訂[/dim]")


def main():
    cli()


if __name__ == "__main__":
    main()
