
from typing import TypedDict, Any

import pandas as pd
from langgraph.graph import StateGraph, START, END
from pathlib import Path
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from agents.planning_agent import PlanningAgent
from agents.repair_agent import RepairAgent
from pipeline.csv_ingestion import read_csv
from pipeline.data_profiler import profile_dataframe
from pipeline.transformation_plan import TransformationPlan
from pipeline.transformation_validator import validate_transformation_plan
from pipeline.transformation_executor import execute_transformation_plan
from pipeline.output_validator import validate_output


MAX_REPAIR_ATTEMPTS = 2


class WorkflowState(TypedDict, total=False):
    file_path: str
    user_request: str
    dataframe: pd.DataFrame
    data_profile: dict[str, Any]
    plan: TransformationPlan
    transformed_df: pd.DataFrame
    repair_attempts: int
    error_message: str
    status: str
    approval_decision: str
    output_path: str


def ingest_csv_node(state: WorkflowState) -> dict:
    df = read_csv(state["file_path"])
    return {"dataframe": df}


def profile_dataframe_node(state: WorkflowState) -> dict:
    profile = profile_dataframe(state["dataframe"])
    return {"data_profile": profile}


def generate_plan_node(state: WorkflowState) -> dict:
    agent = PlanningAgent()
    plan = agent.generate_plan(
        state["user_request"],
        state["data_profile"]
    )
    return {
        "plan": plan,
        "repair_attempts": 0,
        "error_message": "",
        "status": "generated"
    }


def validate_plan_node(state: WorkflowState) -> dict:
    try:
        validate_transformation_plan(
            state["plan"],
            state["dataframe"]
        )
        return {
            "error_message": "",
            "status": "validated"
        }
    except ValueError as exc:
        return {
            "error_message": str(exc),
            "status": "validation_failed"
        }


def execute_plan_node(state: WorkflowState) -> dict:
    try:
        transformed_df = execute_transformation_plan(
            state["plan"],
            state["dataframe"]
        )
        return {
            "transformed_df": transformed_df,
            "error_message": "",
            "status": "success"
        }
    except Exception as exc:
        return {
            "error_message": str(exc),
            "status": "execution_failed"
        }

def validate_output_node(state: WorkflowState) -> dict:
    try:
        validate_output(state["transformed_df"])

        return {
            "error_message": "",
            "status": "success"
        }

    except (TypeError, ValueError) as exc:
        return {
            "error_message": str(exc),
            "status": "output_validation_failed"
        }

def human_approval_node(state: WorkflowState) -> dict:
    transformed_df = state["transformed_df"]

    decision = interrupt({
        "message": "Review the transformed data before saving.",
        "preview": transformed_df.head(10).to_dict(orient="records"),
        "row_count": len(transformed_df),
        "columns": transformed_df.columns.tolist()
    })

    if decision == "approve":
        return {
            "approval_decision": "approve",
            "status": "approved"
        }

    return {
        "approval_decision": "reject",
        "status": "rejected"
    }


def save_output_node(state: WorkflowState) -> dict:
    output_path = Path("data/output/transformed_output.csv")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    state["transformed_df"].to_csv(output_path, index=False)

    return {
        "output_path": str(output_path),
        "status": "saved"
    }

def route_after_approval(state: WorkflowState) -> str:
    if state["approval_decision"] == "approve":
        return "save"

    return "reject"

def repair_plan_node(state: WorkflowState) -> dict:
    attempts = state.get("repair_attempts", 0) + 1

    agent = RepairAgent()
    repaired_plan = agent.repair_plan(
        user_request=state["user_request"],
        data_profile=state["data_profile"],
        failed_plan=state["plan"],
        error_message=state["error_message"]
    )

    return {
        "plan": repaired_plan,
        "repair_attempts": attempts,
        "status": "repair_proposed"
    }


def route_after_validation(state: WorkflowState) -> str:
    if state["status"] == "validated":
        return "execute"

    if state.get("repair_attempts", 0) < MAX_REPAIR_ATTEMPTS:
        return "repair"

    return "failed"


def route_after_execution(state: WorkflowState) -> str:
    if state["status"] == "success":
        return "success"

    if state.get("repair_attempts", 0) < MAX_REPAIR_ATTEMPTS:
        return "repair"

    return "failed"


def mark_failed_node(state: WorkflowState) -> dict:
    return {"status": "failed"}

def route_after_output_validation(state: WorkflowState) -> str:
    if state["status"] == "success":
        return "success"

    if state.get("repair_attempts", 0) < MAX_REPAIR_ATTEMPTS:
        return "repair"

    return "failed"

def build_pipeline():
    workflow = StateGraph(WorkflowState)

    workflow.add_node("ingest_csv", ingest_csv_node)
    workflow.add_node("profile_dataframe", profile_dataframe_node)
    workflow.add_node("generate_plan", generate_plan_node)
    workflow.add_node("validate_plan", validate_plan_node)
    workflow.add_node("execute_plan", execute_plan_node)
    workflow.add_node("validate_output", validate_output_node)
    workflow.add_node("repair_plan", repair_plan_node)
    workflow.add_node("mark_failed", mark_failed_node)
    workflow.add_node("human_approval", human_approval_node)
    workflow.add_node("save_output", save_output_node)

    workflow.add_edge(START, "ingest_csv")
    workflow.add_edge("ingest_csv", "profile_dataframe")
    workflow.add_edge("profile_dataframe", "generate_plan")
    workflow.add_edge("generate_plan", "validate_plan")

    workflow.add_conditional_edges(
        "validate_plan",
        route_after_validation,
        {
            "execute": "execute_plan",
            "repair": "repair_plan",
            "failed": "mark_failed"
        }
    )

    workflow.add_conditional_edges(
    "execute_plan",
    lambda state: (
        "validate_output"
        if state["status"] == "success"
        else (
            "repair"
            if state.get("repair_attempts", 0) < MAX_REPAIR_ATTEMPTS
            else "failed"
        )
    ),
    {
        "validate_output": "validate_output",
        "repair": "repair_plan",
        "failed": "mark_failed"
    }
)

    workflow.add_conditional_edges(
    "validate_output",
    route_after_output_validation,
    {
        "success": "human_approval",
        "repair": "repair_plan",
        "failed": "mark_failed"
    }
)

    workflow.add_conditional_edges(
    "human_approval",
    route_after_approval,
    {
        "save": "save_output",
        "reject": END
    }
)

    workflow.add_edge("save_output", END)
    workflow.add_edge("repair_plan", "validate_plan")
    workflow.add_edge("mark_failed", END)

    return workflow.compile(
    checkpointer=InMemorySaver(
        serde=JsonPlusSerializer(
            pickle_fallback=True,
            allowed_msgpack_modules=[
                ("pipeline.transformation_plan", "TransformationPlan")
            ]
        )
    )
)