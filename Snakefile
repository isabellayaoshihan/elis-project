import sys

PYTHON = sys.executable


rule all:
    input:
        # Raw datasets and SHA-256 checksums
        "data/raw/acs_2024_county_full.csv",
        "data/raw/acs_2024_county_full.sha256",
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/bls_laus_2015_2024_annual.sha256",
        "data/raw/bea_cagdp1_county.csv",
        "data/raw/bea_cagdp1_county.sha256",

        # Pre-integration quality assessment
        "quality_assessment/acs_quality_report.txt",
        "quality_assessment/acs_column_quality.csv",
        "quality_assessment/bls_quality_report.txt",
        "quality_assessment/bea_quality_report.txt",

        # Data cleaning
        "data/processed/acs_2024_county_clean.csv",
        "data/processed/bls_laus_clean.csv",
        "data/processed/bea_cagdp1_clean.csv",
        "data/processed/bea_fips_crosswalk.csv",
        "quality_assessment/acs_cleaning_report.txt",
        "quality_assessment/bls_cleaning_report.txt",
        "quality_assessment/bea_cleaning_report.txt",

        # Data integration
        "data/integrated/county_screened.csv",
        "data/integrated/county_join_audit.csv",
        "data/integrated/integration_exclusions.csv",
        "quality_assessment/integration_manifest.json",
        "quality_assessment/integration_recheck.md",

        # Post-integration verification
        "quality_assessment/integration_verification.json",
        "quality_assessment/excluded_vs_retained.csv",
        "quality_assessment/excluded_vs_retained.md",

        # Data analysis
        "results/analysis_dataset.csv",
        "results/analysis_summary.md",
        "results/rq1_correlations.csv",
        "results/rq1_rq3_models.csv",
        "results/rq2_birthplace_composition.csv",
        "results/rq2_county_differences.csv",
        "results/rq2_education_age.csv",

        # Visualizations
        "results/figures/fig1_rq1_scatter.png",
        "results/figures/fig2_rq1_rq3_coefficients.png",
        "results/figures/fig3_rq2_composition.png",
        "results/figures/fig4_rq2_birthplace.png",



rule acquire_acs:
    input:
        "api_keys.txt",
        program="scripts/acquire_acs.py",
    output:
        "data/raw/acs_2024_county_full.csv",
        "data/raw/acs_2024_county_full.sha256",
    shell:
        "{PYTHON:q} {input.program:q}"


rule acquire_bls:
    input:
        "api_keys.txt",
        "data/raw/acs_2024_county_full.csv",
        program="scripts/acquire_bls.py",
    output:
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/bls_laus_2015_2024_annual.sha256",
    shell:
        "{PYTHON:q} {input.program:q}"


rule acquire_bea:
    input:
        "api_keys.txt",
        program="scripts/acquire_bea.py",
    output:
        "data/raw/bea_cagdp1_county.csv",
        "data/raw/bea_cagdp1_county.sha256",
    shell:
        "{PYTHON:q} {input.program:q}"


rule assess_acs:
    input:
        "data/raw/acs_2024_county_full.csv",
        "data/raw/acs_2024_county_full.sha256",
        program="scripts/acs_quality_assessment.py",
    output:
        "quality_assessment/acs_quality_report.txt",
        "quality_assessment/acs_column_quality.csv",
    shell:
        "{PYTHON:q} {input.program:q}"


rule assess_bls:
    input:
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/acs_2024_county_full.csv",
        program="scripts/bls_quality_assessment.py",
    output:
        "quality_assessment/bls_quality_report.txt",
    shell:
        "{PYTHON:q} {input.program:q}"


rule clean_acs:
    input:
        "data/raw/acs_2024_county_full.csv",
        "data/raw/acs_2024_county_full.sha256",
        "scripts/acs_quality_assessment.py",
        "quality_assessment/acs_quality_report.txt",
        program="scripts/acs_clean.py",
    output:
        "data/processed/acs_2024_county_clean.csv",
        "quality_assessment/acs_cleaning_report.txt",
    shell:
        "{PYTHON:q} {input.program:q}"


rule clean_bls:
    input:
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/acs_2024_county_full.csv",
        "scripts/bls_quality_assessment.py",
        "quality_assessment/bls_quality_report.txt",
        program="scripts/bls_clean.py",
    output:
        "data/processed/bls_laus_clean.csv",
        "quality_assessment/bls_cleaning_report.txt",
    shell:
        "{PYTHON:q} {input.program:q}"


rule assess_bea:
    input:
        "data/raw/bea_cagdp1_county.csv",
        "data/raw/bea_cagdp1_county.sha256",
        "data/raw/acs_2024_county_full.csv",
        "data/processed/bls_laus_clean.csv",
        program="scripts/bea_quality_assessment.py",
    output:
        "quality_assessment/bea_quality_report.txt",
    shell:
        "{PYTHON:q} {input.program:q}"


rule clean_bea:
    input:
        "data/raw/bea_cagdp1_county.csv",
        "data/raw/bea_cagdp1_county.sha256",
        "data/raw/acs_2024_county_full.csv",
        "quality_assessment/bea_quality_report.txt",
        program="scripts/bea_clean.py",
    output:
        "data/processed/bea_cagdp1_clean.csv",
        "data/processed/bea_fips_crosswalk.csv",
        "quality_assessment/bea_cleaning_report.txt",
    shell:
        "{PYTHON:q} {input.program:q}"


rule integrate:
    input:
        "data/raw/acs_2024_county_full.csv",
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/bea_cagdp1_county.csv",
        "data/raw/acs_2024_county_full.sha256",
        "data/raw/bls_laus_2015_2024_annual.sha256",
        "data/raw/bea_cagdp1_county.sha256",
        "data/processed/acs_2024_county_clean.csv",
        "data/processed/bls_laus_clean.csv",
        "data/processed/bea_cagdp1_clean.csv",
        "data/processed/bea_fips_crosswalk.csv",
        "quality_assessment/county_geography_review.csv",
        program="scripts/integrate_cleaned.py",
    output:
        "data/integrated/county_screened.csv",
        "data/integrated/county_join_audit.csv",
        "data/integrated/integration_exclusions.csv",
        "quality_assessment/integration_manifest.json",
        "quality_assessment/integration_recheck.md",
    shell:
        "{PYTHON:q} {input.program:q}"


rule verify_integration:
    input:
        "data/raw/acs_2024_county_full.csv",
        "data/raw/bls_laus_2015_2024_annual.json",
        "data/raw/bea_cagdp1_county.csv",
        "data/processed/bea_fips_crosswalk.csv",
        "quality_assessment/county_geography_review.csv",
        "data/integrated/county_screened.csv",
        "data/integrated/county_join_audit.csv",
        "data/integrated/integration_exclusions.csv",
        program="scripts/check_integration.py",
    output:
        "quality_assessment/integration_verification.json",
    shell:
        "{PYTHON:q} {input.program:q}"

rule compare_excluded_counties:
    input:
        "data/integrated/county_join_audit.csv",
        program="scripts/compare_excluded_counties.py",
    output:
        "quality_assessment/excluded_vs_retained.csv",
        "quality_assessment/excluded_vs_retained.md",
    shell:
        "{PYTHON:q} {input.program:q}"

rule analyze:
    input:
        "data/integrated/county_screened.csv",
        "quality_assessment/integration_verification.json",
        program="scripts/analyze.py",
    output:
        "results/analysis_dataset.csv",
        "results/analysis_summary.md",
        "results/rq1_correlations.csv",
        "results/rq1_rq3_models.csv",
        "results/rq2_birthplace_composition.csv",
        "results/rq2_county_differences.csv",
        "results/rq2_education_age.csv",
    shell:
        "{PYTHON:q} {input.program:q}"


rule visualize:
    input:
        "results/analysis_dataset.csv",
        "results/rq1_rq3_models.csv",
        "results/rq2_education_age.csv",
        "results/rq2_birthplace_composition.csv",
        program="scripts/visualize.py",
    output:
        "results/figures/fig1_rq1_scatter.png",
        "results/figures/fig2_rq1_rq3_coefficients.png",
        "results/figures/fig3_rq2_composition.png",
        "results/figures/fig4_rq2_birthplace.png",
    shell:
        "{PYTHON:q} {input.program:q}"
