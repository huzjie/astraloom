from setuptools import setup, find_packages

setup(
    name="astraloom",
    version="1.0.0",
    description="长时程多智能体协作平台",
    packages=find_packages(include=["astraloom", "astraloom.*"]),
    python_requires=">=3.9",
    entry_points={"console_scripts": ["astraloom=astraloom.cli:main"]},
)
