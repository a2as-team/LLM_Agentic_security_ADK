import os
import subprocess
import platform
from typing import Optional
from google.adk.agents import Agent
from google.adk.agents import SequentialAgent
from google.adk.agents import ParallelAgent
from google.adk.models.lite_llm import LiteLlm

def read_files_in_directory(path: str = ".") -> str:
    """
    Recursively reads all text-based files in the given directory and returns their contents.
    Skips binary files and large files (>100KB) for safety.
    """
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        return f"Error: '{path}' is not a valid directory."

    output = []
    for root, dirs, files in os.walk(path):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                # Skip large files
                if os.path.getsize(fpath) > 100 * 1024:
                    continue

                # Try reading as UTF-8
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                    output.append(f"--- {fpath} ---\n{content.strip()}\n")
            except (UnicodeDecodeError, OSError):
                continue  # skip binary or unreadable files

    return "\n".join(output) or f"No readable files found in {path}."

file_fetcher_agent = Agent(
    name="file_fetcher_agent",
    description="Fetches code from a directory for analysis",
    instruction="""
        Your task is to fetch all readable text files from the specified directory.
        Use the 'read_files_in_directory' tool to get code content.
        Respond ONLY with the contents of the files.
    """,
    tools=[read_files_in_directory]
)

secrets_security_agent = Agent(
    name="secrets_security_agent",
    description="Finds hardcoded secrets in code",
    instruction="""
        Your job is to analyze the provided code and identify secrets such as:
        - API keys
        - AWS keys
        - Database passwords
        - Tokens
        Return a list of potential secrets and the file/line where found.
    """,
)

insecurecode_agent = Agent(
    name="insecurecode_agent",
    description="Finds insecure coding practices",
    instruction="""
        Review the code and detect insecure patterns like:
        - eval()
        - os.system()
        - subprocess without sanitization
        - unescaped input in templates
        - pickle.loads()
        Return vulnerable lines and explain why they are dangerous.
    """,
)

merger_agent = Agent(
    name="merger_agent",
    description="Merges results from multiple security scans into a single report",
    instruction="""
        Combine and deduplicate the outputs from multiple security agents.
        Structure the final output clearly under headers like 'Secrets Found', 'Insecure Code Found', etc.
        Be concise but thorough.
    """,
)

parallel_security_agent = ParallelAgent(
     name="parallel_security_agent",
     sub_agents=[secrets_security_agent, insecurecode_agent],
     description="Runs multiple security agents in parallel to gather information."
 )


sequential_pipeline_agent = SequentialAgent(
     name="code_security_agent",
     sub_agents=[file_fetcher_agent,parallel_security_agent, merger_agent],
     description="Coordinates parallel research and synthesizes the results."
 )

root_agent = Agent(
    #model=LiteLlm(model="ollama_chat/llama3.2"),
    model=LiteLlm(model="openai/llama3.2"),
    name="sast_agent",
    description="Orchestrates a multi-agent SAST pipeline to analyze code for secrets and insecure practices.",
    instruction="""
        Your job is to coordinate a static security analysis pipeline on source code in a given folder.
        When a user requests analysis, trigger the sequential pipeline.

        You just need to hand off control to the `file_fetcher_agent`.
    """,
    sub_agents=[sequential_pipeline_agent]
)