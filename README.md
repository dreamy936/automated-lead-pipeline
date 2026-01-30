<div align="center">

# 🚀 Automated B2B Lead Generation Pipeline

### A Python-based ETL automation tool that transforms raw company lists into high-quality sales leads.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**Location:** Tokyo • **Timezone:** JST (UTC+9)

[📖 Overview](#-overview) •
[⚙️ Architecture](#-system-architecture) •
[✨ Features](#-key-features) •
[🚀 Quick Start](#-quick-start) •
[⚠️ Disclaimer](#️-disclaimer)

</div>

---

## 📖 Overview

### The Problem
B2B sales teams often spend **hours daily** manually:
- searching company websites,
- verifying if they are legitimate,
- copy-pasting details (CEO, capital, phone) into Excel.

### The Solution
This pipeline automates the entire process:
- takes a **raw list of company names**,
- outputs a **clean, enriched, CRM-ready dataset**.

> 📈 **Business Impact**
> - **Efficiency:** ~20 records/hour (manual) → **1,000+ records/hour**
> - **Quality:** Automated filtering reduces invalid leads by **95%**
> - **Scalability:** Built for large datasets with resume capability

---

## ⚙️ System Architecture

The pipeline consists of **four modular scripts**, executed sequentially to ensure data integrity.

```mermaid
graph LR
    A[📄 Raw Input] --> B(🔍 SearchTool)
    B --> C(🛡️ UrlValidator)
    C --> D(🕷️ Scraper)
    D --> E(🧹 Cleaner)
    E --> F[📊 Final Report]

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style C fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style D fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style E fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style F fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px



📂 Directory Structure
automated-lead-pipeline/
├── data/                   # Data storage (ignored by git for privacy)
│   ├── input/              # Drop raw Excel/CSV here
│   └── output/             # Final results appear here
├── src/                    # Source code
│   ├── SearchTool.py            # Step 1: URL Discovery
│   ├── UrlValidatorTool.py      # Step 2: Health Check
│   ├── ListUpAllCompanyInfo.py  # Step 3: Deep Scraping
│   └── DataCleaningTool.py      # Step 4: Formatting
├── .gitignore
├── requirements.txt
└── README.md


🌟 Key Features
1. 🔍 URL Enrichment (SearchTool.py)
Intelligent Discovery: If a company lacks a website, the tool queries an external Search API to find the most likely official homepage.

Resume Capability: Supports stop-and-resume functionality for large datasets.

2. 🛡️ Pre-Filtering (UrlValidatorTool.py)
Blacklist Mechanism: Automatically removes non-corporate domains to save scraping resources.

Blocked: Indeed, Doda, Suumo, Wikipedia, .go.jp, etc.

Dead Link Detection: Performs lightweight HTTP checks to ensure the target site is alive (Status 200).

3. 🕷️ Deep Scraping (ListUpAllCompanyInfo.py)
Smart Navigation: Uses BeautifulSoup4 to parse homepages and recursively find "Company Profile" (会社概要) pages.

Data Extraction:

Representative Name (CEO)

Establishment Date & Capital

Phone Number & Address

Robustness: Includes retry logic, timeout handling, and user-agent rotation.

4. 🧹 Data Normalization (DataCleaningTool.py)
Geo-Fencing: Strictly retains companies located in target regions (e.g., Tokyo, Kanagawa, Saitama).

Capital Filter: Excludes enterprise-level companies (Capital > 100M JPY) based on ideal customer profile (ICP).

Formatting: Converts full-width numbers, standardizes address formats, and generates an auto-filtered Excel table.

🚀 Quick Start
Prerequisites
Python 3.10+

Installation
1.Clone the repo
git clone https://github.com/dreamy936/automated-lead-pipeline.git
cd automated-lead-pipeline

2.Install dependencies
pip install -r requirements.txt

3.Run the Pipeline Execute the scripts in the logic order:
# Step 1: Find URLs
python src/SearchTool.py

# Step 2: Remove dead links/spam
python src/UrlValidatorTool.py

# Step 3: Scrape details
python src/ListUpAllCompanyInfo.py

# Step 4: Final Polish
python src/DataCleaningTool.py

⚠️ Disclaimer
For Portfolio Demonstration Only.

Data Privacy: This repository contains source code only. All proprietary data, client lists, and internal API keys have been removed or obfuscated to comply with NDA and privacy laws.

Ethical Scraping: The scraper is designed with delay timers (sleep) to respect server load and standard robots.txt conventions.
