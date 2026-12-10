# Local Autonomous Data Pipeline Builder

An AI-assisted data engineering application that transforms CSV files using natural-language instructions, local LLM-based planning, deterministic data processing, automated validation, and human approval.

The project explores how AI agents can assist with data engineering tasks while keeping execution controlled, predictable, and reviewable.

## Application Preview

![Application Homepage](screenshots/Auto_data_pipe_builder.png)

## Project Overview

Traditional data-cleaning workflows often require developers to manually write transformation scripts for different datasets.

This project introduces an AI-assisted approach:

1. Upload a CSV dataset.
2. Describe the desired data-cleaning operations in natural language.
3. Let a local AI model generate a structured transformation plan.
4. Validate the plan using deterministic Python rules.
5. Execute approved transformations with Pandas.
6. Validate the transformed output.
7. Allow the AI repair agent to propose corrections when failures occur.
8. Review the results and approve or reject them.
9. Download the approved CSV file.

The application runs locally using Ollama without requiring paid AI APIs or cloud inference.

## Key Features

- **Natural-language instructions:** Describe data-cleaning requirements using ordinary language.
- **AI transformation planning:** A local LLM proposes structured transformation plans.
- **Structured validation:** Pydantic validates the transformation plan schema.
- **Deterministic execution:** Pandas executes predefined, allowlisted operations.
- **AI-assisted error repair:** A repair agent can propose corrected transformation plans.
- **Bounded repair attempts:** The workflow limits repair attempts to two.
- **Output validation:** Checks the structure of transformed datasets.
- **Human approval:** Users must approve the result before it is saved.
- **Interactive interface:** Streamlit provides CSV upload, previews, approval, rejection, and downloads.
- **Automated testing:** Pytest tests the application's core components.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Ollama | Local LLM runtime |
| Qwen2.5-Coder 3B | Local AI model |
| LangGraph | Agent workflow orchestration |
| Pandas | CSV processing and transformations |
| Pydantic | Structured transformation-plan validation |
| Pytest | Automated testing |
| Streamlit | User interface |

## Architecture

The application separates AI decision-making from deterministic data execution.

```text
                 User
                  |
                  v
            Streamlit UI
                  |
                  v
             CSV Ingestion
                  |
                  v
             Data Profiler
                  |
                  v
          AI Planning Agent
                  |
                  v
       Pydantic Plan Validation
                  |
                  v
      Deterministic Plan Validator
                  |
                  v
       Pandas Transformation Executor
                  |
                  v
           Output Validator
                  |
             +----+----+
             |         |
          Success    Failure
             |         |
             |     AI Repair Agent
             |         |
             |    Revalidation
             |         |
             +----+----+
                  |
                  v
          Human Approval
             /       \
         Approve    Reject
            |          |
            v          v
        Save CSV    No Save
            |
            v
        Download
```

### Core Design Principles

**1. AI proposes, Python controls**

The AI model generates transformation plans but does not execute arbitrary Python code.

**2. Declarative transformation plans**

AI-generated instructions use a structured JSON format containing predefined operations and parameters.

**3. Deterministic execution**

The transformation executor implements the supported operations using Pandas.

**4. Validation before execution**

Transformation plans are checked against the dataset and predefined business rules.

**5. Human-in-the-loop control**

The workflow pauses for human approval before saving the final output.

**6. Bounded recovery**

The repair workflow limits the number of repair attempts to prevent endless execution loops.

## Supported Transformations

The current implementation supports:

| Operation | Description |
|---|---|
| `fill_missing` | Replace missing values |
| `drop_missing` | Remove rows containing missing values in a selected column |
| `drop_invalid` | Remove values that cannot be parsed as a supported numeric, datetime, or boolean data type |
| `rename_column` | Rename a column |
| `drop_column` | Remove a column |
| `convert_dtype` | Convert a column to a supported data type |

Supported data types:

- `int64`
- `float64`
- `string`
- `bool`
- `datetime64[ns]`

## Project Structure

```text
local-autonomous-data-pipeline-builder/
│
├── agents/
│   ├── planning_agent.py
│   └── repair_agent.py
│
├── app/
│   └── streamlit_app.py
│
├── config/
│
├── data/
│   ├── input/
│   └── output/
│
├── docs/
│   └── architecture.md
│
├── pipeline/
│   ├── csv_ingestion.py
│   ├── data_profiler.py
│   ├── output_validator.py
│   ├── transformation_executor.py
│   ├── transformation_plan.py
│   ├── transformation_validator.py
│   └── workflow.py
│
├── tests/
│   ├── test_csv_ingestion.py
│   ├── test_data_profiler.py
│   ├── test_output_validator.py
│   ├── test_planning_agent.py
│   ├── test_repair_agent.py
│   ├── test_transformation_executor.py
│   ├── test_transformation_plan.py
│   └── test_transformation_validator.py
│
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.11
- Ollama
- Git (for cloning the repository)

### 1. Clone the repository

Clone this repository from [GitHub](https://github.com/seyfe2023/local-autonomous-data-pipeline-builder).

```bash
git clone https://github.com/seyfe2023/local-autonomous-data-pipeline-builder.git
cd local-autonomous-data-pipeline-builder
```



### 2. Create and activate a Python environment

```bash
conda create -n pipeline_env python=3.11
conda activate pipeline_env
```

Alternatively, use Python's built-in `venv`.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and configure Ollama

Install Ollama from:

https://ollama.com/

Download the local model:

```bash
ollama pull qwen2.5-coder:3b
```

Make sure the Ollama service is running before starting the application.

### 5. Start the application

From the project root:

```bash
streamlit run app/streamlit_app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## Example Usage

Upload a CSV file containing:

```csv
name,age
Alice,30
Bob,unknown
Charlie,25
```

Enter the following instruction:

```text
Convert the age column to int64.
```

The AI planning agent can propose a plan that removes invalid age values before converting the column.

Example transformation plan:

```json
{
  "transformations": [
    {
      "column": "age",
      "operation": "drop_invalid",
      "parameters": {
        "dtype": "int64"
      }
    },
    {
      "column": "age",
      "operation": "convert_dtype",
      "parameters": {
        "dtype": "int64"
      }
    }
  ]
}
```

The resulting dataset:

```csv
name,age
Alice,30
Charlie,25
```

The user can review the transformed dataset, approve or reject it, and download the approved CSV.

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

The current implementation has **60 passing automated tests**.

## Security and Limitations

Security and execution control are important design considerations.

- Arbitrary AI-generated Python code is not executed.
- Only predefined transformation operations are supported.
- Transformation plans undergo schema and business-rule validation.
- Repair attempts are bounded.
- Human approval is required before saving output.

This is a local educational and portfolio project, not a production-hardened data processing platform.

Additional security hardening, resource limits, file handling improvements, and broader integration testing would be needed before production deployment.

## Future Improvements

Potential improvements include:

- Persistent execution history and metadata using SQLite.
- More comprehensive workflow integration tests.
- Additional data-quality checks.
- Support for larger datasets and performance optimization.
- Improved transformation-plan visualization.
- More robust file and error handling.
- Deployment and containerization.

## Learning Objectives

This project demonstrates practical experience with:

- AI agent development.
- Local LLM integration.
- LangGraph workflow orchestration.
- Data ingestion and transformation.
- Structured output validation.
- Deterministic data processing.
- Error handling and bounded recovery.
- Human-in-the-loop AI systems.
- Automated testing.
- Interactive application development.

---

**Project:** Local Autonomous Data Pipeline Builder  
**Focus:** Data Engineering | AI Engineering | Agentic Workflows  
**Status:** Version 1 – Core functionality implemented  

## Author

Seyfemichael Beraki Araya

Junior Data Engineer | AI & GenAI

GitHub: https://github.com/seyfe2023

LinkedIn: https://linkedin.com/in/seyfemichael-araya-a82290288/
