from agent_framework.openai import OpenAIChatClient
from agent_framework import chat_middleware
from dotenv import load_dotenv
import os
from context_provider import DSAStateProvider
from agent_framework import Agent , Message 
from tools import run_code_jdoodle
from instructions import agent_instructions
import asyncio, json

load_dotenv()

client=OpenAIChatClient(
    model=os.getenv("OPENAI_MODEL"),
    api_key=os.getenv("OPENAI_API_KEY")
)


def initialize_dsa_state(session, problem: str, sample_input,expected_output,language: str = "python3") -> None:
    session.state["dsa"] = {
        "problem": problem,
        "language": language,
        "sample_input":sample_input,
        "expected_output":expected_output,
        "attempts":[]
    }


dsa_agent=Agent(
    name="dsa_agent",
    description="you are dsa problem solving agent",
    instructions=agent_instructions,
    client=client,
    tools=[run_code_jdoodle],
    context_providers=[DSAStateProvider()]
)
session = dsa_agent.create_session(session_id="dsa")

problem = "Given N, check whether N is even or odd and return True or False."
sample_input = "5\n"
expected_output = "True"

initialize_dsa_state(session, problem=problem, language="python3",sample_input=sample_input,expected_output=expected_output)


async def main():
    dsa = session.state["dsa"]

    for _ in range(3):
        res = await dsa_agent.run(
            messages=[Message(role="user", contents="Solve the given DSA problem.")],
            session=session,
        )
      
        response=json.loads(res.text.strip())
        print(response)
        print(type(response))
        code = response.get("code", "")
        tool_response = response.get("tool_output", {})

        actual_output = (tool_response.get("output") or "")
        status_code = tool_response.get("statusCode")
        error = tool_response.get("error")

        passed = actual_output.strip() == dsa["expected_output"].strip()

        # append attempt
        dsa = session.state["dsa"]
        dsa["attempts"].append({
            "code": code,
            "tool_output": {
                "output": actual_output,
                "statusCode": status_code,
                "error": error,
            },
            "passed": passed,
        })

        if passed:
            print("PASSED")
            print(response)
            return

        # If tool itself failed (credentials/request), no point retrying
        if error:
            print("TOOL ERROR; STOPPING")
            print(response)
            return

    print("FAILED AFTER 3 ATTEMPTS")
    print(dsa["attempts"][-1])

asyncio.run(main())