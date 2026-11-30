# Tools Reference - Quick Lookup

## Task Management

*   **create_task**(`project_name`, `language`) → Creates task, returns task_uuid
    
*   **clone_task**(`source_task_uuid`, `new_project_name`) → Duplicates task
    
*   **delete_task**(`task_uuid`, `confirm`=False) → Delete task
    
*   **bulk_delete_tasks**(`task_uuids`, `confirm`=False) → Delete multiple tasks
    
*   **lookup_task**(`query`) → Find by UUID/name/semantic
    
*   **list_all_tasks**(`dummy`) → List all tasks
    
*   **update_task_name**(`task_uuid`, `new_project_name`) → Update just project name
    
*   **update_task_summary**(`task_uuid`, `summary`, `project_name`="") → Update summary
    
*   **update_task_name_and_summary**(`task_uuid`, `new_project_name`, `new_summary`) → Update both
    

## File Operations

*   **write_file**(`task_uuid`, `relative_path`, `content`) → Create/edit file
    
*   **read_file**(`task_uuid`, `relative_path`) → Read file
    
*   **list_files**(`task_uuid`) → List all files
    
*   **search_files**(`pattern`, `file_type`="") → Cross-task search
    

## Execution

*   **run_command**(`task_uuid`, `command`, `image`) → Local execution
    
*   **run_with_network**(`task_uuid`, `command`, `image`) → Network-enabled
    

## Docker

*   **build_docker_image**(`task_uuid`, `image_name`) → Build from Dockerfile
    
*   **run_docker_container**(`task_uuid`, `image`, `command`="") → Run container
    
*   **delete_docker_image**(`image_name`) → Remove image
    

## Utilities

*   **check_executor**() → Verify executor health
    

## System Tools (Open WebUI)

*   **search_web**, **fetch_url** → Web search
    
*   **list_knowledge**, **query_knowledge_files**, **view_knowledge_file** → KB access
    
*   **search_memories**, **add_memory** → Memory
    
*   **search_notes**, **view_note**, **write_note** → Notes
    
*   **search_chats**, **view_chat** → Chat history
    
*   **execute_code** → Code interpreter
    
*   **generate_image**, **edit_image** → Images
    
*   **get_current_timestamp**, **calculate_timestamp** → Time
    

## Rules

*   Task tools require task_uuid
    
*   Relative paths only
    
*   UUIDs must be exact
    
*   Use update_task_name for quick renames
    
*   Use update_task_name_and_summary for major updates