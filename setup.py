"""Legacy setup.py kept for compatibility (publishing uses pyproject.toml).
This file is intentionally minimal to avoid pulling platform-specific
build dependencies (py2app) during modern PEP 517 builds.
"""
from setuptools import setup


if __name__ == "__main__":
    # Keep this minimal so legacy installers that still run setup.py
    # won't trigger platform-specific packaging tools.
    setup()
