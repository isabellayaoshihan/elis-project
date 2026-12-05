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


### API Key Configuration

The data acquisition scripts require API credentials from three government data providers:

- [U.S. Census Bureau API](https://api.census.gov/data/key_signup.html)
- [Bureau of Labor Statistics API](https://data.bls.gov/registrationEngine/)
- [Bureau of Economic Analysis API](https://apps.bea.gov/API/signup/)

Obtain and activate the required API keys before running the workflow. Create a file named `api_keys.txt` in the root directory of the project repository using the following format:

```txt
CENSUS_API_KEY = "YOUR_CENSUS_API_KEY"
BLS_API_KEY = "YOUR_BLS_API_KEY"
BEA_API_KEY = "YOUR_BEA_API_KEY"
```

Replace the placeholders with your own API keys. The file is excluded from version control through [.gitignore](.gitignore) to prevent the disclosure of private credentials.

No modifications to the Python scripts are required.



 ### Reproducibility and Data Versioning

The workflow retrieves data directly from government APIs. Because data providers may revise previously published estimates, subsequent executions may produce differences in raw datasets, SHA-256 checksums, and analytical results.

During workflow testing on December 5, 2026, changes were observed in the BEA GDP estimates, while differences observed in the BLS raw API responses included response-time metadata.

The main analytical findings remained consistent. However, the p-value for GDP growth in the unweighted robustness model changed from 0.0344 to 0.0548, affecting its statistical significance at the 5% level.

The input datasets, corresponding checksums, and analytical outputs committed to the repository preserve the data versions used in the reported findings.
