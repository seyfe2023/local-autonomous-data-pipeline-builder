# Architecture

## Project Objective

The project aims to build a fully local application that accepts CSV files, profiles data quality, uses AI to propose structured declarative transformation plans, validates and executes approved transformations using deterministic Python, tests the results, repairs failures with a maximum of two attempts, and requires human approval before saving the final output.

## Technology Stack

- **Python**: For application development and execution.
- **Ollama**: For running the AI model locally.
- **Qwen2.5-Coder 3B**: A local AI model for generating structured declarative transformation plans.
- **LangGraph**: For managing and orchestrating the agent workflow.
- **Pandas**: For data manipulation and transformation execution.
- **Pydantic**: For validating transformation plan structures and data types.
- **Pytest**: For automated testing.
- **Streamlit**: For building the user interface.
- **SQLite**: For storing execution history and metadata.

## Architecture Components

### CSV Ingestion

1. **CSV File Upload**: Accepts CSV files from users.
2. **Input Validation**: Checks that uploaded files are readable, well-formed, and within defined file and data limits.

### Deterministic Data Profiler

1. **Data Quality Assessment**: Analyzes data quality metrics such as missing values, duplicate entries, data types, and potential outliers.
2. **Profile Storage**: Stores relevant profiling results and metadata in SQLite.

### AI Planning Agent

1. **Transformation Proposals**: Uses Qwen2.5-Coder 3B to generate structured JSON transformation plans based on the CSV data profile and the user's requirements.
2. **Structured Output**: Produces declarative instructions rather than executable Python code.

### Deterministic Plan Validator

1. **Schema Validation**: Uses Pydantic to validate the structure and data types of generated plans.
2. **Rule Enforcement**: Checks whether requested operations are supported and whether their parameters are valid.
3. **Operation Allowlist**: Ensures that only explicitly supported transformation operations can be executed.
4. **Execution Limits**: Enforces limits on the number of operations and other execution constraints.

### Controlled Execution Engine

1. **Execution Control**: Executes only validated, allowlisted declarative transformation operations using deterministic Python and Pandas.
2. **No Arbitrary Code Execution**: Never executes AI-generated Python code or arbitrary commands.

### Automated Testing Component

1. **Deterministic Test Definition**: Defines tests to verify expected transformation behavior and data quality requirements.
2. **Test Execution**: Uses Pytest to verify that transformations produce the expected results.
3. **Output Validation**: Checks transformed data for expected columns, data types, and defined quality rules.

### AI Repair Agent

1. **Failure Analysis**: Receives execution or testing errors and relevant context.
2. **Repair Proposal**: Proposes a corrected declarative transformation plan.
3. **Bounded Repair Attempts**: Python application logic enforces a maximum of two repair attempts. The AI agent cannot override this limit.

### Human Approval Component

1. **Approval Workflow**: Requires human review before the final output is saved.
2. **Review Process**: Provides a Streamlit interface for reviewing transformation results and approving or rejecting the output.

### SQLite Metadata Storage

1. **Execution History**: Stores execution logs, timestamps, results, and error information.
2. **Metadata Management**: Maintains relevant application and workflow metadata.
3. **CSV Storage Separation**: Stores metadata in SQLite while keeping input and output CSV files separately.

## Core Design Principle

AI agents propose structured declarative transformation plans. Deterministic Python components validate inputs and plans, enforce rules, execute approved transformations, test results, and enforce workflow limits.

## Architectural Decision: Declarative Transformation Plans

Version 1 uses declarative transformation plans rather than AI-generated executable Python scripts.

1. The AI Planning Agent generates structured JSON transformation plans, not executable Python scripts.
2. Pydantic validates the structure and data types of the plans.
3. A separate deterministic Python validator checks whether each requested operation is supported and whether its parameters are valid.
4. The application maintains an explicit allowlist of supported transformation operations.
5. The deterministic Python execution engine performs approved transformations using Pandas.
6. AI agents never directly execute Python code, arbitrary commands, or access the user's filesystem.
7. If execution or testing fails, the Repair Agent can propose a corrected transformation plan. Python enforces a maximum of two repair attempts.
8. The user must approve the final result before it is saved to the final output location.

## Execution Security

- **No arbitrary AI-generated Python execution**: AI-generated code can introduce security risks. Version 1 avoids this by using declarative plans and predefined Python operations.
- **Allowlisted execution**: Only explicitly supported operations with validated parameters can be executed.
- **Controlled file access**: File operations are restricted to the directories and files required by the application.
- **Resource management**: File size, operation count, execution time, and memory usage should be limited where practical.
- **No false sandbox claims**: Subprocess execution alone is not a secure sandbox. The application should not claim complete isolation or security merely because it uses separate processes.

### No Arbitrary Code Execution in Version 1

The application does not execute AI-generated Python code. All transformations are represented as declarative plans and executed through predefined, allowlisted Python operations. This reduces execution risks but does not eliminate all security concerns. Input validation, file access restrictions, and resource limits remain necessary.

## Data Validation

- **CSV Input Validation**: Checks that uploaded CSV files are readable, well-formed, and within defined limits.
- **Pydantic Plan Validation**: Validates the structure and data types of AI-generated transformation plans.
- **Deterministic Rule Validation**: Checks supported operations, required parameters, column references, and transformation constraints.
- **Final Output Validation**: Verifies the resulting data after execution, including expected columns, data types, and defined quality requirements.

## LangGraph Responsibilities

LangGraph manages workflow state and transitions, coordinates sequential agent execution, handles conditional routing after validation and testing, and supports a human approval checkpoint before final output is saved.

The maximum of two repair attempts is enforced by deterministic Python application logic rather than relying on the AI agent or LangGraph alone.

## Storage

SQLite stores execution history and metadata. CSV input and output files are stored separately in designated project directories.

## Local Hardware Constraints

The development machine has 8 GB RAM. Use one Qwen2.5-Coder 3B model sequentially through Ollama. Keep inference requests small and avoid running multiple models concurrently. No paid APIs or cloud inference.

## Workflow

1. **CSV Input**: The user uploads a CSV file.
2. **Input Validation**: The application checks that the file is readable and meets defined input limits.
3. **Data Profiling**: The deterministic profiler analyzes the data and produces a quality profile.
4. **AI Planning**: Qwen2.5-Coder 3B proposes a structured JSON transformation plan based on the profile and user requirements.
5. **Schema Validation**: Pydantic validates the generated plan.
6. **Rule Validation**: The deterministic plan validator checks operations, parameters, and allowlist restrictions.
7. **Transformation Execution**: The Controlled Execution Engine executes approved operations using deterministic Python and Pandas.
8. **Automated Testing**: Pytest and deterministic output checks verify the transformation results.
9. **Failure Handling**: If execution or testing fails, the AI Repair Agent may propose a corrected plan. Python enforces a maximum of two repair attempts.
10. **Human Approval**: The user reviews the transformed data and approves or rejects the result.
11. **Final Output**: Only an approved output is saved to the designated output location.

## Development Milestones

- **Foundation**: Set up the project, implement CSV ingestion, input validation, and deterministic data profiling.
- **Iteration 1**: Define the transformation plan schema, implement the AI Planning Agent, and build deterministic plan validation.
- **Iteration 2**: Implement the allowlisted Pandas execution engine and automated testing.
- **Iteration 3**: Integrate the AI Repair Agent and enforce the maximum of two repair attempts.
- **Iteration 4**: Implement the human approval workflow and final output handling.
- **Iteration 5**: Add execution history, improve error handling, and review performance and security.

## Summary

The Local Autonomous Data Pipeline Builder is a fully local application that combines AI-assisted transformation planning with deterministic data processing and validation.

AI agents propose and repair declarative transformation plans. Deterministic Python validates those plans, enforces execution rules, performs approved transformations, and tests the results. Human approval is required before final output is saved.

The architecture uses Python, Ollama, Qwen2.5-Coder 3B, LangGraph, Pandas, Pydantic, Pytest, Streamlit, and SQLite. It is designed to work within the available local hardware constraints without paid APIs or cloud inference.

## Technical Requirements

- Keep all specified technologies in the project architecture.
- Do not execute arbitrary AI-generated Python code in version 1.
- Do not claim subprocess execution is secure sandboxing.
- Do not give AI agents unrestricted execution or filesystem access.
- Keep AI reasoning separate from deterministic validation and execution.
- Enforce a maximum of two repair attempts through Python application logic.
- Require human approval before saving final output.
- Keep the architecture concise, consistent, and aligned with the actual implementation.