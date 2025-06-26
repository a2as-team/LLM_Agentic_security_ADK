import os
import subprocess
import platform
from typing import Optional
from google.adk.agents import Agent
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

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/llama3.2"),
    name="sast_agent",
    description="Reads source code from a directory and performs analysis",
    instruction="""
        When the user asks to analyze or scan a folder, use the `read_files_in_directory` tool to collect the file contents.
        You will receive all file contents in plain text. Use that to find secrets, insecure code, or summarize what the code does.
        Finds hardcoded secrets in code
        Your job is to analyze the provided code and identify secrets such as:
        - API keys
        - AWS keys
        - Database passwords
        - Tokens
        Return a list of potential secrets and the file/line where found.
        
        Finds insecure coding practices
        Review the code and detect insecure patterns like:
        - eval()
        - os.system()
        - subprocess without sanitization
        - unescaped input in templates
        - pickle.loads()
        Return vulnerable lines and explain why they are dangerous.
    """,
    tools=[read_files_in_directory]
)