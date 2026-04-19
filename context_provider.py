from __future__ import annotations

from typing import Any

from agent_framework import AgentSession, ContextProvider, SessionContext,Message

class DSAStateProvider(ContextProvider):
    def __init__(self) -> None:
        super().__init__("dsa")

    async def before_run(
    self,
    *,
    agent: Any,
    session: AgentSession | None,
    context: SessionContext,
    state: dict[str, Any],
) -> None:

       
      language = state.get("language", "python3")
      problem = state.get("problem", "")
      sample_input = state.get("sample_input", "")
      expected_output = state.get("expected_output", "")
      attempts = state.get("attempts", [])

      if not attempts:
         context.extend_instructions(
               self.source_id,
               "DSA task context:\n"
               f"Language: {language}\n\n"
               f"Problem:\n{problem}\n\n"
               f"Sample Input:\n{sample_input}\n\n"
               f"Expected Output:\n{expected_output}\n"
         )
         return

      # 2) On retries, inject ONLY the last attempt summary (no redundancy)
      last = attempts[-1]

      last_code = last.get("code", "")
      last_tool_output = last.get("tool_output", {})

      last_output = last_tool_output.get("output", "")
      last_status = last_tool_output.get("statusCode", "")
      last_error = last_tool_output.get("error", None)

      context.extend_instructions(
         self.source_id,
         "Previous attempt summary (use this to fix the solution):\n"
         f"- language: {language}\n"
         f"- statusCode: {last_status}\n"
         f"- expected_output:{expected_output}\n"
         f"- actual_output_got:{ last_output}\n"
         f"- error: {last_error}\n\n"
         "Previous code you generated:\n"
         f"```python\n{last_code}\n```\n\n"
      )