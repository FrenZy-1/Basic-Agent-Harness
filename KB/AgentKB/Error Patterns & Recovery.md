# Error Patterns & Recovery

## Common Issues

### Token Overflow

**Symptoms**: 200k+ tokens, slow responses  
**Fix**:

*   Shrink system prompt (keep only rules)
    
*   Don't embed full tool lists
    
*   Limit chat history (10-20 messages)
    
*   Use KB retrieval instead of inline docs
    
*   Sub-agent isolation (minimal context)
    

### Tool Call Failures

**Symptoms**: Invalid JSON, null values, simulated calls  
**Fix**:

*   Always send valid JSON
    
*   Use `{}` not `null`
    
*   Follow tool schema exactly
    
*   Don't fake/tool call in explanations
    

### Sub-Agent Bloat

**Symptoms**: Recursive token explosion  
**Fix**:

*   Pass minimal context only
    
*   NO full system prompt to sub-agents
    
*   NO full KB dumps
    
*   Specific task + tools only
    

### Context Pollution

**Symptoms**: Repeated info, growing history  
**Fix**:

*   Enable conversation trimming
    
*   Summarize old messages
    
*   Use Task State Object instead of chat history
    
*   Prefer compressed states
    

## Retry Logic

1.  First failure → Explain issue, try alternative
    
2.  Second failure → Ask user for clarification
    
3.  Persistent failure → Escalate or pause
    

## Fallback Behavior

*   Can't find answer → "I don't know" + ask for help
    
*   Uncertain → Request clarification
    
*   Tool unavailable → Explain + work around
    

## Prevention

*   Always validate before tool calls
    
*   Check returncodes
    
*   Confirm paths exist
    
*   Verify UUIDs are exact