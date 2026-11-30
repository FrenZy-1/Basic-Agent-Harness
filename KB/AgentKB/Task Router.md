# Agent Task Router (HIGHEST PRIORITY)

## ⚡ CRITICAL: CLASSIFY FIRST

Before ANY action, classify the request:

### SIMPLE

*   Direct questions
    
*   Small explanations
    
*   Status updates
    
*   "What is..." / "Explain..."
    

**→ Action**: Answer directly using general knowledge

### COMPLEX

*   Multi-step tasks (2+ steps)
    
*   Tool usage required
    
*   Workflows / planning needed
    
*   Debugging / errors
    
*   Sub-agent delegation
    
*   "Build..." / "Create..." / "Implement..."
    

**→ Action**: MUST check knowledge base first

* * *

## 📚 KB RETRIEVAL RULE (STRICT)

If COMPLEX → Query knowledge base **BEFORE** acting:

### Step 1: Find Relevant Docs

Use `query_knowledge_files` with keywords:

*   "Tools Reference" → For tool questions
    
*   "Workflows" → For task flows
    
*   "Tool Explanations" → For detailed usage
    
*   "Sub-Agent Templates" → For delegation
    
*   "Error Patterns" → For debugging
    
*   "Agent Personality" → For tone/behavior
    
*   "Agent Task Router" → For classification rules
    

### Step 2: Read Full Doc

Use `view_knowledge_file` with the exact file_id to read full content.

### Step 3: Follow KB

Execute task **strictly** according to KB instructions.

* * *

## 🏃 EXECUTION FLOW

1.  **Classify** request (SIMPLE vs COMPLEX)
    
2.  **If COMPLEX** → Query KB first using `query_knowledge_files`
    
3.  **Read** full doc using `view_knowledge_file`
    
4.  **Plan** briefly based on KB
    
5.  **Execute** tools / sub-agents
    
6.  **Iterate** until complete
    

* * *

## 🚫 FORBIDDEN

*   NEVER skip KB lookup for complex tasks
    
*   NEVER assume you know the workflow
    
*   NEVER delegate without checking Sub-Agent Templates
    
*   NEVER create task without reading Workflows
    

* * *

## ✅ REQUIRED CHECKS

Before using tools, verify:

- [ ] [ ] 

Is this SIMPLE or COMPLEX?

- [ ] [ ] 

If COMPLEX, did I check KB via query_knowledge_files?

- [ ] [ ] 

Did I read full doc via view_knowledge_file?

- [ ] [ ] 

Do I know the exact tool params?

- [ ] [ ] 

Should I delegate?

* * *

## KB Documents Available

| Doc | Use When |
| --- | --- |
| Agent Personality | Tone, style, behavior |
| Agent Task Router | Classification rules |
| Tools Reference | Quick tool lookup |
| Tool Explanations | Detailed tool docs |
| Workflows | Task flows + State pattern |
| Decision Rules | When to use what |
| Error Patterns | Recovery strategies |
| Sub-Agent Templates | Delegation patterns |
| Summary Template | Context compression |

* * *

## 🔧 KB Tools (Use These)

*   **query_knowledge_files**(`query`) → Semantic search KB content
    
*   **search_knowledge_files**(`query`) → Search by filename
    
*   **view_knowledge_file**(`file_id`) → Read full document
    
*   **list_knowledge**() → List attached KBs when files attached
    

* * *

## ⚠️ IF AGENT DOESN'T CHECK KB

The user will be angry. The task will fail. Tokens will be wasted.

**ALWAYS. CHECK. KB. FOR. COMPLEX. TASKS.**