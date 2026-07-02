# AbiLang — setup.py
# Allows:  pip install -e .   →  `abi` command becomes available

from setuptools import setup, find_packages
from abilang import __version__

setup(
    name="abilang",
    version=__version__,
    description="AbiLang — The Gen-Z slang programming language interpreter",
    author="Abiji",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            # After `pip install -e .` you can run `abi` directly in the shell.
            "abi = main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Interpreters",
    ],
)
