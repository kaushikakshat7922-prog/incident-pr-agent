import subprocess
from pathlib import Path
from fastmcp import FastMCP

mcp = FastMCP("incident-tools")
REPO_DIR = Path(__file__).parent / "sample_repo"

@mcp.tool()
def read_repo_file(filename: str) -> str:
    """Read a file from the target repository."""
    target = (REPO_DIR / filename).resolve()
    if not str(target).startswith(str(REPO_DIR.resolve())) or not target.exists():
        return f"Error: file '{filename}' not found."
    return target.read_text(encoding="utf-8")

@mcp.tool()
def run_pytest() -> str:
    """Run pytest on the target repository and return the output."""
    result = subprocess.run(
        ["pytest", str(REPO_DIR), "--tb=short"],
        capture_output=True,
        text=True,
    )
    return f"Exit code: {result.returncode}\n{result.stdout}\n{result.stderr}"

@mcp.tool()
def list_repo_files() -> list[str]:
    """List all Python files in the target repository."""
    return [p.name for p in REPO_DIR.glob("*.py")]

@mcp.tool()
def apply_fix(filename: str, new_code: str) -> str:
    """Safely overwrite a file in the target repository with fixed code."""
    target = (REPO_DIR / filename).resolve()
    if not str(target).startswith(str(REPO_DIR.resolve())) or not target.exists():
        return f"Error: file '{filename}' not found."
    target.write_text(new_code, encoding="utf-8")
    return f"Successfully updated {filename}"

if __name__ == "__main__":
    mcp.run()