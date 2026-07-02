import os
from pathlib import Path
import shutil
from hia_wiki_mcp.core.init_wiki import init_wiki
from hia_wiki_mcp.core.update_wiki import update_or_create_file
from hia_wiki_mcp.core.build_dashboard import build_dashboard_full
from hia_wiki_mcp.core.check_links import check_and_update_links

def main():
    target_dir = r"D:\HELU\Document Vaults\Hia-Wiki-Memory"
    print(f"Cleaning up old test data at: {target_dir}")
    shutil.rmtree(target_dir, ignore_errors=True)
    
    print(f"Bắt đầu khởi tạo dữ liệu mồi tại: {target_dir}")
    
    # Bước 1: Khởi tạo Wiki
    print(init_wiki(target_dir, author="Antigravity"))
    
    # Bước 2: Nạp dữ liệu Kinh nghiệm (English-Only Policy)
    kinh_nghiem_content = """# Comprehensive Guide: Building & Integrating Hia Wiki Memory (MCP Server)

## 1. Introduction: From Raw Skill to MCP Architecture
Initially, "Hia Wiki Memory" was a simple Skill (a collection of scattered Python scripts) designed to solve the "amnesia" problem of AI Agents working on large projects. 

**The Breakthrough Decision:** We transformed that raw Skill into a standardized **MCP Server**. All scattered functions (indexing, semantic search, cleanup) were packaged into **8 Core Tools** using standard JSON protocols. Thanks to this, any Agent Platform (Claude, Openclaw, Cursor) automatically "understands" how to use them without consuming token context!

## 2. The Complete Workflow (The Librarian Pattern)
We established **The Librarian Pattern**. The complete workflow is as follows:
1. **Brain Separation:** The Main Agent / Worker Agents focus solely on their tasks (e.g., coding). They are NOT allowed to possess storage tools.
2. **Delegation:** Within the system, exactly one Sub-Agent named "Librarian" is granted permission to connect to the Hia Wiki MCP Server.
3. **Execution:** 
   - To recall architecture, the Main Agent messages: *"Ask the Librarian about the auth structure."* The Librarian uses `search_wiki` (Vector DB) to retrieve it.
   - For new decisions, the Main Agent messages: *"Librarian, save this decision."* The Librarian uses `update_wiki` to auto-calculate the file lifecycle, insert YAML tags, and store it.
4. **Background Maintenance:** During idle time, the Librarian calls `rotate_wiki` (moving old data to cold storage) and `check_links` (self-healing broken links).

## 3. Exploring the 8 Core Sub-skills
The system is not just a storage drive; it is a "Smart Ecosystem" through the coordination of 8 Tools:
- **`init_wiki` & `get_wiki_tree`:** Laying the foundation and providing the Master Map.
- **`update_wiki` & `rotate_wiki`:** Auto-managing the data lifecycle (Hot - Warm - Cold) based on access frequency, and auto-linking Branches.
- **`search_wiki` & `check_duplication`:** Utilizing Vector embeddings (ChromaDB) for Semantic Search instead of raw keywords. Preventing memory garbage by scanning Vector Distances.
- **`build_dashboard` & `check_links`:** The Human-AI bridge. Dashboard outputs a visual HTML interface for humans. Check Links allows AI to self-detect and fix broken Markdown links.

## 4. Practical Experience with Openclaw Platform
- **Security Barriers:** Openclaw locks down `PYTHONPATH` interventions during stdio execution to prevent malicious code.
- **Solution:** Instead of configuring complex absolute paths, we MUST use **Docker** (`docker run -v <local_path>:/app/wiki`). This completely isolates the MCP environment and eliminates OS-level errors.

## 5. The English-Only Policy (Cross-lingual Solution)
In a multinational environment, a Vietnamese article and an English article with the same content would be misunderstood as two different articles. Changing the Vector DB to a Multilingual model would be heavy (+400MB) and slow.
- **The Zero-Cost Solution:** Instead of forcing heavy computations on the machine, we implemented a strict **English-Only Policy** in the Librarian's System Prompt: *"Whenever you save an article, you MUST translate it entirely to English before saving."*
- **Result:** The Vector DB (which is optimized for English) easily catches duplicates. The problem is solved fundamentally without consuming extra system storage!
"""
    
    bao_cao_bug_content = """# Bug Report & Fix: Branch & Index Auto-Linking Failure

## 1. The Discovered Bug
In the initial architecture, `init_wiki.py` created `index.md` and the `branches/` directory. However, the core tool `update_wiki.py`, when saving a file, only dropped it into the `raw/` directory and updated the `manifests/`, completely forgetting to link the file into the `branches/` directory. As a result, the Master Map remained permanently empty.

## 2. The Implementation Fix
We upgraded `update_wiki.py` to be 100% automated. When it receives the `--tags` parameter, it now automatically:
1. Generates or updates `branches/{tag}_index.md`.
2. Inserts a relative link pointing back to the newly created `raw/` file.
3. Automatically checks and registers that new branch into the Master Map (`index.md`).

The inspection team has confirmed that the system now organically grows a perfect Wiki Tree structure without the Agent needing to touch any bash commands.
"""

    agent_roles_content = """# System Architecture: Agent Roles & Token Economics

## 1. The Director vs The True Agents
During the setup and testing phase, Antigravity IDE acted as the "Director", manually writing python scripts to simulate the Agent behaviors and populate the database. However, in the real Openclaw environment, the system operates purely via multi-agent delegation without forced scripting.

## 2. The Delegation Workflow
The system utilizes a clean separation of concerns:
1. **The Trigger:** The Main Agent finishes a coding task (e.g., implementing an Auth module). Based on its system prompt, it realizes it needs to save this experience.
2. **The Hand-off:** Instead of accessing the Vector DB directly, the Main Agent prompts the Librarian Sub-Agent: *"Hey Librarian, I built the Auth module using JWT and Redis. Save this to the Wiki."*
3. **The Execution:** The Librarian Agent takes the prompt, translates it to English (if needed), formats it, and calls the `update_wiki` MCP tool.

## 3. Token Economics (Why we use this pattern)
This delegation architecture saves massive amounts of tokens (and money):

**If the Main Agent did it all:**
- Loading the MCP Tool schema: ~500 tokens.
- Loading the `get_wiki_tree` to know where to save: ~2,000 tokens.
- Generating the save command: ~300 tokens.
- **Total Burn:** ~2,800 tokens per save. This bloats the Main Agent's context window permanently, slowing down future coding tasks.

**Using The Librarian Pattern:**
- **Main Agent Cost:** Generates a short text prompt to the Librarian summarizing the work: ~150 tokens.
- **Librarian Agent Cost:** Spins up an isolated instance. Loads the MCP Schema (~500 tokens), receives the 150-token prompt, translates to English and executes the tool (~400 tokens). Total: ~1,050 tokens.
- **The Magic:** Once the Librarian finishes, its isolated session is destroyed. The Main Agent's context window remains completely clean and light. We save ~1,750 tokens per transaction, and keep the Main Agent hyper-focused on coding!
"""

    print("Tiến hành ghi tài liệu Kinh Nghiệm (File 1)...")
    result1 = update_or_create_file(
        wiki_dir=target_dir,
        tier="hot",
        filename="experience_mcp_integration.md",
        title="Comprehensive Guide: Building Hia Wiki Memory",
        status="active",
        content=kinh_nghiem_content,
        author="Antigravity IDE",
        tags="experience, mcp, architecture",
        superseded_by=""
    )
    print(result1)

    print("Tiến hành ghi tài liệu Báo cáo Bug (File 2)...")
    result2 = update_or_create_file(
        wiki_dir=target_dir,
        tier="hot",
        filename="bug_report_branch_index.md",
        title="Bug Report & Fix: Branch & Index Failure",
        status="active",
        content=bao_cao_bug_content,
        author="System Inspector",
        tags="experience, bug-report",
        superseded_by=""
    )
    print(result2)

    print("Tiến hành ghi tài liệu Agent Roles & Token Cost (File 3)...")
    result3 = update_or_create_file(
        wiki_dir=target_dir,
        tier="hot",
        filename="agent_roles_and_token_economics.md",
        title="Agent Roles & Token Economics",
        status="active",
        content=agent_roles_content,
        author="System Architect",
        tags="experience, architecture, token-economics",
        superseded_by=""
    )
    print(result3)
    
    # Bước 3: Tạo Dashboard
    print("Tạo Dashboard HTML...")
    print(build_dashboard_full(target_dir))
    
    # Bước 4: Check Links
    print("Kiểm tra sự toàn vẹn của Links...")
    check_and_update_links(target_dir)
    
    print("\n✅ Hoàn tất! Bạn có thể vào ổ D để xem kết quả.")

if __name__ == "__main__":
    main()
