# Helping Hands Donation Network

**Zero-Waste Food Redistribution & Biogas Energy Platform**  
*Societal Internship Project (SIP) — School of Technology, Woxsen University (Academic Year 2025–2029)*

---

## Project Overview

**Helping Hands Donation Network** addresses two interconnected global challenges: **food wastage** and **hunger**, while eliminating landfill pollution through a **zero-waste biogas integration**.

1. **Edible Surplus Food** uploaded by restaurants, hotels, dhabas, supermarkets, and events is discovered in real time by **NGOs, orphanages, old-age homes, and shelters**, then transported via **community volunteers** or integrated delivery links (**Zomato / Swiggy partners**).
2. **Spoiled or Non-Edible Food** is automatically redirected to **biogas plants** for **4-stage anaerobic digestion**, producing renewable methane fuel (`50–75% CH4`) and nutrient-rich organic fertilizer.

### Aligned Sustainable Development Goals (SDGs)
- **SDG-1: No Poverty** — Free nutritious meals for vulnerable communities.
- **SDG-2: Zero Hunger** — Direct surplus redistribution to orphanages, old-age homes, and shelters.
- **SDG-12: Responsible Consumption & Production** — 3R Zero-Waste model (Reduce, Reuse, Recycle).

---

## System Architecture

```mermaid
flowchart LR
    A["Donors (Restaurants / Hotels / Dhabas)"] -->|Upload Surplus| B["Helping Hands Web Platform & SQLite DB"]
    B -->|Edible Food| C["Food Receiver Module (NGOs / Orphanages / Old-Age Homes)"]
    C --> D["Volunteer & Delivery Network"]
    D --> E["NGO Monitoring & Transparency Audit"]
    B -->|Spoiled / Non-Edible| F["Biogas Plant (Anaerobic Digestion)"]
    F --> G["Methane Gas (50-75% CH4) + Organic Fertilizer"]
```

---

## Repository Structure

```text
helping-hands-donation-network/
├── docs/                           # Responsive website (GitHub Pages ready!)
│   ├── index.html                  # Multi-module UI (Home, Upload, Request, Delivery, NGO, Biogas, About, Admin)
│   ├── styles.css                  # Responsive styling
│   └── app.js                      # Dual-mode logic (Live SQLite API + Static GitHub Pages fallback)
├── scripts/                        # Python codes & analytics tools
│   ├── biogas_calculator.py        # 4-stage anaerobic digestion simulator (CLI + module)
│   ├── food_waste_analyzer.py      # Restaurant/dhaba field-research CSV analyzer
│   ├── database.py                 # SQLite schema, seeding & CRUD operations
│   └── seed_database.py            # CLI tool to initialize/reset helping_hands.db
├── data/
│   └── field_research_sample.csv   # Sample field data (F3 Family Restaurant, Suhana Dhaba, etc.)
├── tests/
│   └── test_helping_hands.py       # Unit & HTTP API integration test suite
├── server.py                       # Python stdlib web server + REST API + SQLite backend
├── .github/workflows/ci.yml        # GitHub Actions CI workflow
├── .gitignore
├── LICENSE
└── README.md
```

---

## Running Locally (Full-Stack Mode with SQLite)

Requires **Python 3.10+** (zero third-party `pip` packages needed):

```bash
# 1. Start the full-stack server (serves ./docs + REST API + SQLite database)
python server.py
```

Open your browser to: https://helping-hands-donation-network.onrender.com

---

## Running the Standalone Python Codes

### 1. Biogas Yield & Zero-Waste Calculator
Models slurry formation (1:1 water ratio), anaerobic decomposition, gas composition (50–75% CH4), energy potential (kWh), cooking hours, and organic fertilizer output:

```bash
python scripts/biogas_calculator.py --waste-kg 120 --methane-pct 62
```

### 2. Field Research Food-Waste Analyzer
Analyzes daily restaurant and dhaba waste logs (such as **F3** and **Suhana**):

```bash
python scripts/food_waste_analyzer.py --input data/field_research_sample.csv
```

### 3. Seed or Reset the SQLite Database

```bash
python scripts/seed_database.py --reset
```

### 4. Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

---

## How to Post This Project to GitHub & Host Live on GitHub Pages

1. Create a new repository on GitHub named `helping-hands-donation-network`:  
   `https://github.com/pallavitutta222-collab/helping-hands-donation-network`
2. Push this folder using Git:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Helping Hands Donation Network website and Python backend"
   git branch -M main
   git remote add origin https://github.com/pallavitutta222-collab/helping-hands-donation-network.git
   git push -u origin main
   ```
   *(Or upload the files directly on GitHub via **Add file -> Upload files**.)*
3. **Enable GitHub Pages** to host the website for free:
   - Go to **Settings -> Pages** in your GitHub repository.
   - Under **Build and deployment**, set **Source** to **Deploy from a branch**.
   - Select branch **`main`** and folder **`/docs`**, then click **Save**.
   - Once deployed, the static site is available at:  
     `https://pallavitutta222-collab.github.io/helping-hands-donation-network/`
   - For **multi-user shared database persistence** across all visitors, deploy the same GitHub repository on **Render** (`render.com` -> **New + -> Blueprint** using `render.yaml`).

---

## Project Team & Credits

- **Team Members:**
  - Pallavi Tutta (`25WU0101163`) — [Email](mailto:pallavitutta222@gmail.com) | [GitHub](https://github.com/pallavitutta222-collab) | [LinkedIn](https://www.linkedin.com/in/pallavi-tutta-924492384)
  - Ayitha Mithila Chowdary (`25WU0102327`)
  - Hrishika Birru (`25WU0101047`)
- **Mentor:** Prof. Meher Gayatri Devi Tiwari  
- **SIP Coordinator:** Dr. Dharavat Nagaraju  
- **1st Year Program Director:** Dr. Venkat Narayana Pappula  
- **Institution:** School of Technology, Woxsen University
