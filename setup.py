from pathlib import Path

from setuptools import find_namespace_packages, setup

HERE = Path(__file__).parent

setup(
    name="ckanext-requirement-levels",
    version="0.1.0",
    description="Shows the fields of a ckanext-scheming dataset form by requirement level (required, recommended, optional) and hides chosen fields in the form",
    long_description=(HERE / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="Bjorn Hagstrom",
    author_email="bjorn@hagstrom.nu",
    url="https://github.com/bjornhagstrom/ckanext-requirement-levels",
    project_urls={
        "Changelog": "https://github.com/bjornhagstrom/ckanext-requirement-levels/blob/main/CHANGELOG.md",
        "Issue Tracker": "https://github.com/bjornhagstrom/ckanext-requirement-levels/issues",
    },
    packages=find_namespace_packages(include=["ckanext", "ckanext.*"]),
    # The legacy declaration of the ckanext namespace, as CKAN and most extensions have it: the wheel then installs a
    # -nspkg.pth file that adds this package's directory to ckanext's path. Without it, a CKAN whose ckanext/__init__.py uses
    # pkg_resources.declare_namespace (setuptools before 81) does not see the package unless another extension declares it.
    namespace_packages=["ckanext"],
    include_package_data=True,
    license="MIT",
    python_requires=">=3.10",
    install_requires=["pyyaml"],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
    ],
    entry_points={"ckan.plugins": ["requirement_levels=ckanext.requirement_levels.plugin:RequirementLevelsPlugin"]},
)
