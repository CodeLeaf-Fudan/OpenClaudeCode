"""
Setup script for OpenClaudeCode
"""
from setuptools import setup, find_packages

setup(
    name="openclaudecode",
    version="0.1.0",
    description="A simplified Python implementation of Claude Code",
    author="OpenClaudeCode Team",
    packages=find_packages(),
    install_requires=[
        "aiofiles>=23.2.1",
    ],
    entry_points={
        "console_scripts": [
            "openclaude=OpenClaudeCode.main:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)