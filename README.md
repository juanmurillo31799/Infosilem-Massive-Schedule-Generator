# INFOSILEM Student Scheduling Automation Pipeline

## Overview

This repository contains an automated data processing pipeline designed to simplify and streamline the generation of student schedules using **INFOSILEM** (Berger-Levrault). While the output is formatted for an example Student Information System (SIS) such as Banner, the logic is highly adaptable for any university combining pre-admission score data, multiple language/math proficiency tiers, and automated scheduling systems.

The core problem this project solves is linking individual, complex student admission metrics (like Pearson Digital Language Exam scores, Calculus placement, and writing foundational needs) into a standardized format that a generic scheduling optimization engine like INFOSILEM can safely consume. 

After INFOSILEM parses the incoming constraints and returns "Demand Allocations", this pipeline processes that abstract scheduling output back into specific student identifiers for a final bulk import into the university's SIS.

## Repository Structure

```text
.
├── data/
│   ├── dummy_input/              # Anonymized dummy dataset mirroring actual inputs
│   └── output/                   # Processed outputs ready to be loaded to INFOSILEM and SIS
├── src/
│   ├── generate_programs.py      # Translates admission scores to INFOSILEM program files
│   └── allocate_demand.py        # Translates INFOSILEM allocations back to student IDs
├── requirements.txt              # Python library dependencies
└── README.md                     # You're reading this!
```

*Note: All hardcoded institutional specificities have been strictly scrubbed and replaced with generic dummy values (e.g. FSM100 - Freshman Seminar) to protect data privacy. The data provided here is safe and artificial.*

## How to Use this Pipeline

### A. Environment and Inputs

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Place the latest **Admissions Report** (e.g., from an Admissions Portal) into `data/dummy_input/Reporte admitidos/`.
3. Provide the baseline `Programs.csv` mapping in `data/dummy_input/Programs/`.

### B. Execution Part 1: Program Projection
Run the main projection engine:
```bash
python src/generate_programs.py
```

**What this does**:
- Analyzes Math, English, and Writing proficiency scores.
- Assigns students to generalized program codes based on combinations of these requirements.
- Spits out `data/output/Programs.csv`, which is cleanly formatted to be ingested by **INFOSILEM**.
- Generates a `Pre_banner` backup file that maps which specific student is grouped under which generic INFOSILEM identifier.

### C. Import to INFOSILEM
1. Open your INFOSILEM Dashboard.
2. Navigate to `Tools → Import/Export → CSV Files Import`.
3. Upload the freshly generated `Programs.csv`.
4. Run the **Demand Allocation** tool in the dashboard (ensure "Distribute allocations across all components" is checked).
5. Export the results via the `CSV Files Export` tool. 
6. Download `Demand allocations.csv` and `Demand allocations - Demand allocation components.csv` and place them in `data/dummy_input/Demand_allocations/`.

### D. Execution Part 2: SIS Final Linking
Run the allocation matching script:
```bash
python src/allocate_demand.py
```

**What this does**:
- Ingests the generic structural allocation matrix exported from INFOSILEM.
- Cross-references the matrix utilizing the `Pre_banner` file to map specific slots to strictly defined Student IDs.
- Merges in any required auxiliary seminar courses (like FSM100).
- Generates a master `FINAL_SIS_Upload.csv` ready for mass upload to your final SIS (e.g. Banner).

## Technologies Used
- **Python** (Pandas, Numpy, Datetime, OS modules)
- **INFOSILEM Suite** (Targeted Integration)
- **Student Information System (SIS)** structures 

## Professional Impact
By programmatically linking varying scoring metrics to automated scheduler input formats, this framework reduces hours of manual spreadsheet matching into a 2-step Python execution, eliminating human input error during critical enrollment periods. 
