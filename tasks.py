"""
Task automation for soccer-data-collector using invoke.

This module provides tasks for building, testing, and maintaining
the soccer-data-collector package.
"""

import shutil
from invoke import Context, task


@task(aliases=["c"])
def clean(c: Context) -> None:
    """Clean up transient files."""
    patterns = [
        "__pycache__",
        ".pytest_cache",
        "build",
        "dist",
        "*.egg-info",
        ".mypy_cache",
        ".coverage",
        "coverage.xml",
        "*.log",
        "junit.xml",
        "htmlcov",
    ]

    for pattern in patterns:
        c.run(f"rm -rf {pattern}")
        shutil.rmtree(pattern, ignore_errors=True)

    # Recursively remove test artifacts
    c.run("find ./tests -type f -name '.coverage' -exec rm -f {} +")
    c.run("find ./tests -type f -name 'junit.xml' -exec rm -f {} +")
    c.run("find ./tests -type f -name 'coverage.xml' -exec rm -f {} +")
    c.run("find ./tests -type d -name '__pycache__' -exec rm -rf {} +")
    c.run("find ./tests -type d -name '.pytest_cache' -exec rm -rf {} +")
    c.run("find ./tests -type d -name 'htmlcov' -exec rm -rf {} +")
    c.run("find ./tests -type d -name '.mypy_cache' -exec rm -rf {} +")


@task(
    pre=[clean],
    aliases=["i"],
    help={"prod": "Install production dependencies."},
)
def install(c: Context, prod: bool = False) -> None:
    """Install dependencies."""
    c.run('pip install --upgrade "pip>=21.3"')
    c.run("pip install flit")
    c.run("pip install build")

    if prod:
        print("Installing production dependencies ...")
        c.run("flit install --deps production")
    else:
        print("Installing development dependencies...")
        c.run("flit install --symlink")  # install package in editable mode


@task(aliases=["f"])
def format_code(c: Context) -> None:
    """Format code using black and isort."""
    c.run("isort src/ tests/ tasks.py")
    c.run("black src/ tests/ tasks.py")


@task(aliases=["l"], pre=[format_code])
def lint(c: Context) -> None:
    """Lint code using flake8, pylint, and isort."""
    c.run("flake8 src/ tests/ tasks.py")
    c.run("pylint src/ tests/ tasks.py")
    c.run("isort --check-only src/ tests/ tasks.py")


@task(aliases=["t"])
def test(c: Context) -> None:
    """Run tests using pytest."""
    c.run("pytest")


@task(aliases=["b"])
def build(c: Context) -> None:
    """Build the project."""
    c.run("python -m build")


@task(aliases=["m"])
def mypy(c: Context) -> None:
    """Type check using mypy."""
    c.run("mypy .")


@task(aliases=["s"])
def sort_imports(c: Context) -> None:
    """Sort imports using isort."""
    c.run("isort .")


@task(aliases=["p"])
def pylint(c: Context) -> None:
    """Lint code using pylint."""
    c.run("pylint .")


@task(aliases=["cov"])
def coverage(c: Context) -> None:
    """Run tests with coverage report."""
    c.run("pytest --cov=src --cov-report=html --cov-report=term-missing")


@task(aliases=["qa"])
def quality_assurance(c: Context) -> None:
    """Run all quality assurance checks."""
    format_code(c)
    lint(c)
    mypy(c)
    test(c)


@task(aliases=["prep"])
def prepare_release(c: Context) -> None:
    """Prepare for release by running all checks."""
    clean(c)
    install(c)
    quality_assurance(c)
    build(c)


@task(aliases=["vendors"])
def test_vendors(c: Context) -> None:
    """Test vendor parsers."""
    c.run("python -c 'from soccer_data_collector import VendorParserFactory; print(\"Vendor factory imported successfully\")'") 