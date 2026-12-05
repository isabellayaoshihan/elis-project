# elis-project
IS 477 course project

Project contributor: Eric Shi, Lyric Li, Isabella Yao，Susu Tran






### Software Requirements and Environment Setup

The workflow requires Python 3.12, Git, and the Python packages specified in [requirements.txt](requirements.txt). Git is required by the integration script to record the source commit hash for data provenance.

We recommend creating a dedicated Conda environment:

```bash
conda create -n is477-workflow python=3.12 pip git -y
conda activate is477-workflow
python -m pip install -r requirements.txt
```

For macOS and Linux users, ensure that the Conda environment's executables are prioritized:

```bash
export PATH="$CONDA_PREFIX/bin:$PATH"
```

Verify the environment before executing the workflow:

```bash
python --version
git --version
snakemake --version
python -m pip check
```

The workflow was successfully tested using Python 3.12, Git 2.45.2, and Snakemake 9.13.7.




 ### Reproducibility and Data Versioning

The workflow retrieves data directly from government APIs. Because data providers may revise previously published estimates, subsequent executions may produce differences in raw datasets, SHA-256 checksums, and analytical results.

During workflow testing on December 5, 2026, changes were observed in the BEA GDP estimates, while differences observed in the BLS raw API responses included response-time metadata.

The main analytical findings remained consistent. However, the p-value for GDP growth in the unweighted robustness model changed from 0.0344 to 0.0548, affecting its statistical significance at the 5% level.

The input datasets, corresponding checksums, and analytical outputs committed to the repository preserve the data versions used in the reported findings.
