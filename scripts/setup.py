#!/usr/bin/env python3
"""
Setup script for Multi-Chain Wallet Profiling Engine (MCWPE)
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="mcwpe",
    version="1.0.0",
    author="MCWPE Team",
    author_email="contact@mcwpe.dev",
    description="Multi-Chain Wallet Profiling Engine - Professional blockchain wallet analysis tool",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/mcwpe/mcwpe",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business :: Financial",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "mcwpe=src.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.ini"],
    },
    keywords="blockchain, wallet, analysis, ethereum, defi, nft, profiling",
    project_urls={
        "Bug Reports": "https://github.com/mcwpe/mcwpe/issues",
        "Source": "https://github.com/mcwpe/mcwpe",
        "Documentation": "https://github.com/mcwpe/mcwpe/blob/main/README.md",
    },
)