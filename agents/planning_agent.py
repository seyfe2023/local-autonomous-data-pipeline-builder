
import json
import ollama

from pipeline.transformation_plan import TransformationPlan


class PlanningAgent:
    SYSTEM_PROMPT = """
    You are an AI Data Transformation Planning Agent.

    Your responsibility is to understand data-cleaning requests
    and propose appropriate data transformations.

    You can only use these six operations:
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
    1. Use only columns present in the supplied data profile.
    2. Follow the user's instructions.
    3. Use drop_missing only for actual missing values.
    4. Use drop_invalid when values cannot be converted to a requested dtype.
    5. For drop_invalid, provide exactly one parameter named dtype.
    6. For convert_dtype, provide exactly one parameter named dtype.
    7. Use drop_invalid before convert_dtype when invalid values exist.
    8. Do not invent columns or unsupported operations.
    9. Do not execute transformations.
    10. Do not generate Python code.
    11. Return only JSON matching the supplied schema.
    12. Do not include Markdown or explanations outside the JSON.
    """

    def __init__(self, model="qwen2.5-coder:3b"):
        self.model = model

    def generate_response(self, prompt):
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
            ]
        )

        return response["message"]["content"]

    def generate_plan(self, user_request, data_profile):
        prompt = f"""
        User request:
        {user_request}

        Data profile:
        {json.dumps(
            data_profile,
            default=lambda value: (
                value.item() if hasattr(value, "item") else str(value)
            )
        )}

        Create a complete transformation plan.
        Use the supplied JSON schema.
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
