
import json
import ollama

from pipeline.transformation_plan import TransformationPlan


class RepairAgent:
    SYSTEM_PROMPT = """
    You are an AI Data Repair Planning Agent.

    Your responsibility is to repair failed transformation plans.

    Allowed operations:
    - fill_missing
    - drop_missing
    - drop_invalid
    - rename_column
    - drop_column
    - convert_dtype

    Allowed dtypes:
    - int64
    - float64
    - string
    - bool
    - datetime64[ns]

    Rules:
    1. Return a complete corrected transformation plan.
    2. Use only columns present in the supplied data profile.
    3. Use only the allowed operations and dtypes.
    4. Never use object as a dtype.
    5. Preserve the original user request.
    6. Read the error message carefully.
    7. Use drop_missing only for actual missing values.
    8. Use drop_invalid when values cannot be converted to the requested dtype.
    9. For drop_invalid, provide exactly one parameter named dtype.
    10. For convert_dtype, provide exactly one parameter named dtype.
    11. When using drop_invalid before convert_dtype, always use the exact same dtype for both operations.
    12. If the requested dtype is int64, drop_invalid must use int64, not float64.
    13. If the requested dtype is float64, drop_invalid must use float64.
    14. Do not invent unsupported operations.
    15. Do not execute transformations.
    16. Do not generate Python code.
    17. Return only JSON matching the supplied schema.
    """

    def __init__(self, model="qwen2.5-coder:3b"):
        self.model = model

    def repair_plan(
        self,
        user_request,
        data_profile,
        failed_plan,
        error_message
    ):
        if isinstance(failed_plan, TransformationPlan):
            failed_plan = failed_plan.model_dump()

        prompt = f"""
        Original user request:
        {user_request}

        Data profile:
        {json.dumps(
            data_profile,
            default=lambda value: (
                value.item() if hasattr(value, "item") else str(value)
            )
        )}

        Failed transformation plan:
        {json.dumps(failed_plan)}

        Error message:
        {error_message}

        Diagnose the failure.

        Return a complete corrected plan that preserves the
        original user request.

        If conversion to int64 or float64 fails because of invalid
        values, use drop_invalid with the requested dtype before
        convert_dtype.

        Do not use drop_missing to remove text such as "unknown".
        """

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": self.SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format=TransformationPlan.model_json_schema()
        )

        response_content = response["message"]["content"]

        return TransformationPlan.model_validate_json(
            response_content
        )
