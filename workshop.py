import json
import os
import shlex

from azure.containerapps.sandbox import SandboxGroupClient, endpoint_for_region
from azure.containerapps.sandbox.models import EgressPolicy
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI


INVENTORY = """toy,requested,in_stock
wooden train,120,85
teddy bear,75,90
robot,150,110
"""

TOOLS = [{
    "type": "function",
    "function": {
        "name": "run_python",
        "description": "Run Python in an isolated workshop sandbox.",
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string"}},
            "required": ["code"],
            "additionalProperties": False,
        },
    },
}]


def main():
    required_settings = (
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_DEPLOYMENT",
        "AZURE_REGION",
        "AZURE_SUBSCRIPTION_ID",
        "AZURE_RESOURCE_GROUP",
        "AZURE_SANDBOX_GROUP",
    )
    missing_settings = [name for name in required_settings if not os.environ.get(name)]
    if missing_settings:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing_settings)
        )

    credential = DefaultAzureCredential()
    model = OpenAI(
        base_url=os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
        api_key=get_bearer_token_provider(credential, "https://ai.azure.com/.default"),
    )
    group = SandboxGroupClient(
        endpoint_for_region(os.environ["AZURE_REGION"]),
        credential,
        subscription_id=os.environ["AZURE_SUBSCRIPTION_ID"],
        resource_group=os.environ["AZURE_RESOURCE_GROUP"],
        sandbox_group=os.environ["AZURE_SANDBOX_GROUP"],
    )

    sandbox = None
    try:
        sandbox = group.begin_create_sandbox(
            disk="python-3.12",
            labels={"demo": "christmas-workshop"},
            auto_suspend_seconds=300,
            auto_suspend_mode="Memory",
            egress_policy=EgressPolicy(
                default_action="Deny", traffic_inspection="Full", enforcement_mode="Enforced"
            ),
        ).result()
        print(f"Sandbox: {sandbox.sandbox_id}")
        sandbox.write_file("/tmp/inventory.csv", INVENTORY)

        messages = [
            {
                "role": "system",
                "content": (
                    "You are Santa's workshop analyst. Use the run_python tool. "
                    "Use only the Python standard library and local files; no network."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Read /tmp/inventory.csv. For each toy calculate the shortage "
                    "as max(requested - in_stock, 0). Write a human-readable report "
                    "to /tmp/report.txt and print it. Use the provided tool."
                ),
            },
        ]
        response = model.chat.completions.create(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            messages=messages,
            tools=TOOLS,
            tool_choice={"type": "function", "function": {"name": "run_python"}},
            parallel_tool_calls=False,
        )
        message = response.choices[0].message
        if not message.tool_calls or len(message.tool_calls) != 1:
            raise RuntimeError("The model did not return exactly one tool call.")
        call = message.tool_calls[0]
        if call.function.name != "run_python":
            raise RuntimeError(f"Unexpected tool: {call.function.name}")
        code = json.loads(call.function.arguments)["code"]
        print("\n--- Agent-generated Python ---")
        print(code)
        result = sandbox.exec("python -c " + shlex.quote(code))
        print("\n--- Sandbox output ---")
        print(result.stdout)
        if result.exit_code != 0:
            raise RuntimeError(f"Sandbox command failed ({result.exit_code}): {result.stderr}")

        report_before = sandbox.read_file("/tmp/report.txt")
        print("\nStopping the sandbox...")
        sandbox.stop()
        print(f"State: {sandbox.get().state}")
        input("Press Enter to resume the same sandbox...")
        sandbox.resume()
        sandbox.wait_for_running(timeout=180)
        report_after = sandbox.read_file("/tmp/report.txt")
        if report_before != report_after:
            raise RuntimeError("Report changed across stop and resume.")
        print("\n--- Restored report ---")
        print(report_after.decode("utf-8"))
        print("The report survived stop and resume.")
    finally:
        if sandbox is not None:
            print(f"Deleting sandbox {sandbox.sandbox_id}...")
            # sandbox.delete()
        group.close()
        credential.close()


if __name__ == "__main__":
    main()
