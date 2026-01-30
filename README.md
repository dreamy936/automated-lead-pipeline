Corporate Data Acquisition & Cleaning Pipeline
📖 Project Overview
This project is a full-stack ETL (Extract, Transform, Load) automation pipeline designed to generate high-quality B2B sales leads. It transforms raw, incomplete company lists into enriched, verified, and strictly formatted datasets ready for CRM integration.

Business Impact:

Automation: Replaced a manual process of searching and verifying companies one by one.

Efficiency: Capable of processing thousands of records per hour.

Quality Control: Implemented strict filtering logic (location, capital, domain validity) to ensure high lead conversion rates.

⚙️ System Architecture & Workflow
The pipeline consists of four modular Python scripts that execute sequentially. Data flows from raw input to a final, polished Excel report.

graph TD
    A[<b>Input File</b><br>Raw Company List] -->|Read CSV| B(<b>1. SearchTool.py</b><br>Enrichment)
    B -->|Found URLs| C(<b>2. UrlValidatorTool.py</b><br>Filtering)
    C -->|Valid URLs Only| D(<b>3. ListUpAllCompanyInfo.py</b><br>Deep Scraping)
    D -->|Raw Details| E(<b>4. DataCleaningTool.py</b><br>Normalization)
    E -->|Formatted Table| F[<b>Final Output</b><br>Cleaned Excel Report]

    style B fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style C fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style D fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style E fill:#e1f5fe,stroke:#01579b,stroke-width:2px

    🛠️ Module Breakdown
1. SearchTool.py (Enrichment)
Goal: Identify official websites for companies using only their names and locations.

Logic: utilizing an API wrapper (e.g., Bing Search/Google Search) to query Company Name + Location + Official Site.

Feature: Implements intelligent result parsing to distinguish between official homepages and directory listings.

2. UrlValidatorTool.py (Pre-Processing)
Goal: Eliminate noise and dead links before the heavy scraping phase to save resources.

Blacklist Mechanism: Automatically excludes non-corporate domains such as job portals (Indeed, Doda), real estate aggregators (Suumo, Homes), and government sites (.go.jp).

Health Check: Performs lightweight HTTP HEAD/GET requests to ensure the target URL is reachable (Status 200).

3. ListUpAllCompanyInfo.py (Deep Scraping)
Goal: Extract structured data from unstructured HTML.

Smart Navigation: Uses BeautifulSoup4 to parse homepages and recursively find "Company Profile" (会社概要) pages.

Extraction: Scrapes key fields including:

Representative Name (CEO)

Establishment Date

Capital Amount

Phone Number

Resilience: Includes retry logic and timeout handling for slow servers.

4. DataCleaningTool.py (Data Transformation)
Goal: Finalize data for business use.

Business Logic Filtering:

Geo-Fencing: Strictly retains companies located in Tokyo, Kanagawa, or Saitama.

Capital Filter: Excludes enterprise-level companies (Capital > 100M JPY) based on target user persona.

Normalization:

Standardizes full-width Japanese numbers to half-width.

Cleans representative names (removes titles like "CEO", "Director").

Formats capital values into standard units (e.g., "1,000万円").

Output: Generates a styled Excel file with auto-filters applied using OpenPyXL.

🚀 Installation & Usage
Prerequisites
Python 3.10+

Pip (Python Package Manager)

1. Clone the repository
git clone https://github.com/YourUsername/Corporate-Lead-Automation.git
cd Corporate-Lead-Automation

2. Install dependencies
pip install pandas openpyxl requests beautifulsoup4

3. Configuration
Create a .env file or export your environment variables for the search API (if applicable). Note: Internal API keys have been removed from this public repository.

4. Run the Pipeline
Run the scripts in the following order:
# Step 1: Search for URLs
python src/SearchTool.py

# Step 2: Validate and Filter URLs
python src/UrlValidatorTool.py

# Step 3: Scrape Company Details
python src/ListUpAllCompanyInfo.py

# Step 4: Clean and Format Data
python src/DataCleaningTool.py

🛡️ Disclaimer
This repository is intended for portfolio demonstration purposes only.

Data Privacy: All proprietary data, customer lists, and internal API keys have been removed or obfuscated.

Compliance: The scraping logic respects standard robots.txt conventions and includes delay timers (sleep) to prevent server overload.

👨‍💻 Author
[Amber Yang]

QA | Automation