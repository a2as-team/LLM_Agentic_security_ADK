# 🔐 Agentic SAST System with Local LLMs

This project demonstrates how to build lightweight, local **Static Application Security Testing (SAST)** tools using **small, local LLMs** (like `llama3.2` via Ollama) and the **Google ADK (Agent Development Kit)**. It includes both **single-agent** and **parallel multi-agent** architectures for scanning source code for vulnerabilities and hardcoded secrets.

---

## 📁 Project Structure

```text
.
├── security_agent_parallel/   # Multi-agent pipeline (fetcher → parallel analyzers → merger)
│   └── agent.py
│
├── security_agent_single/     # Single-agent monolithic SAST implementation
│   └── agent.py
│
├── vulnerable_code/           # A deliberately vulnerable Flask app to test the agents
│   └── vulnerablecode.py
```

---

## ⚙️ Agents Overview

### 🔁 `security_agent_parallel/agent.py`

Implements a **multi-stage pipeline** using `google.adk.agents.SequentialAgent` and `ParallelAgent`:

- **`file_fetcher_agent`**: Reads all readable source files in a directory.
- **`secrets_security_agent`**: Detects hardcoded secrets like API keys, passwords, tokens.
- **`insecurecode_agent`**: Identifies insecure code patterns like `eval()`, `os.system()`, `pickle.loads()`.
- **`merger_agent`**: Combines results from multiple analyzers into a single clear report.
- **`sast_agent`**: Orchestrates the full analysis process.

### 🧠 `security_agent_single/agent.py`

A simpler, standalone **single-agent** setup:

- Reads files
- Analyzes both secrets and insecure code patterns
- Outputs a unified report using a single local LLM context

---

## 🧪 Testing: `vulnerable_code/vulnerablecode.py`

This intentionally insecure Flask app includes:

- 🗝️ **Hardcoded Secrets**: API keys, AWS credentials, passwords  
- 🐚 **RCE**: via `os.system`  
- 🧠 **Eval Injection**: via `eval()`  
- 💣 **Unsafe Deserialization**: via `pickle.loads()`  
- 🌐 **XSS**: with `render_template_string()`  
- 📤 **Path Traversal**: in both upload and download endpoints  

Use this app as a testbed to evaluate how well your agents detect real-world vulnerabilities.

---

## 🚀 Running the Agents

1. **Start Ollama (or other LiteLLM-compatible backends)**:
   ```bash
   ollama run llama3.2
   ```

2. **Run an agent via ADK**:
   ```bash
   adk run --app security_agent_parallel  # or security_agent_single
   ```

3. **Test it**:
   Point the UI to any folder path like `./vulnerable_code/` to start analysis.

---

## 🧩 Requirements

- Python 3.10+
- [Google ADK](https://github.com/google-deepmind/adk)
- [Ollama](https://ollama.com/) for local LLMs
- Flask (for vulnerable app testing)

---

## 📚 Blog Title Suggestions

- *"I Built a Local LLM Agent That Finds Secrets in Your Code"*
- *"Static Code Analysis with Agentic Pipelines — Powered by Local LLMs"*

---

## 🛡️ Disclaimer

This project is for educational and research purposes only. The vulnerabilities in `vulnerable_code/` are real and dangerous — **do not deploy this app as-is**.

---

## 🧠 Credits

- Built with [Google ADK](https://google.github.io/adk-docs/)
- LLMs via [Ollama](https://ollama.com)



![image](https://github.com/user-attachments/assets/4af4e00f-4161-46cc-b219-13b227e5ec02)
![image](https://github.com/user-attachments/assets/f2b4604b-859b-479e-871a-481e5101e5db)
![image](https://github.com/user-attachments/assets/c90ee19b-28ce-4797-9003-ecb53ae5f93c)
![image](https://github.com/user-attachments/assets/4ed5fd9f-2ad5-4fa7-bcd1-70c550ab9f11)
![image](https://github.com/user-attachments/assets/35c2b337-a89c-4afb-b87a-63b2540af937)



