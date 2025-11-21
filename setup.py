from setuptools import setup, find_packages

setup(
    name="pqmpc",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "numpy",
    ],
    author="PQ-MPC Lab",
    description="A modular implementation of Virtual SSFHE with Rejection Sampling",
)