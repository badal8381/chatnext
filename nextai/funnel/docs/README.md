# Funnel Workflow Builder Documentation

## Overview

Funnel is a comprehensive workflow builder system for NextAI that enables visual creation and automation of complex business processes. It provides a node-based interface for building workflows with various triggers, actions, and conditional logic.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Core Components](#core-components)
3. [Node Types](#node-types)
4. [Workflow Execution](#workflow-execution)
5. [Node Categories](#node-categories)
6. [API Reference](#api-reference)

## Architecture Overview

The Funnel system consists of several key components:

- **Funnel Workflow**: The main container for a workflow instance with variables and execution status
- **Funnel Task**: Individual task execution units that process nodes
- **Funnel Node**: Node definitions with configurations and FormIO schemas
- **Funnel Definition**: Workflow definitions and configurations
- **Funnel Published**: Published versions of workflows ready for execution

### System Flow

```
Trigger → Create Workflow → Create Tasks → Execute Actions → Handle Results
```

## Core Components

### 1. Funnel Workflow

The workflow container that manages:
- **Variables**: JSON storage for workflow-wide variables
- **Status**: running, finished, stopped, or failed
- **Priority**: Execution priority (0-2, with 0 being highest)
- **Funnel**: Link to published funnel configuration

### 2. Funnel Task

Individual execution units that:
- Process specific nodes in the workflow
- Track execution status (pending, executing, completed, failed, cancelled)
- Maintain parent-child relationships for nested tasks
- Store execution results and error information

### 3. Node Execution Flow

1. Task retrieves node configuration from `Funnel Node`
2. Executes node logic based on type (trigger, action, awaiting_action)
3. Updates workflow variables
4. Creates child tasks for connected nodes
5. Updates task status

## Node Types

### 1. Triggers
Starting points for workflows that respond to events:

- **Manual Trigger** (`manual_trigger`): User-initiated workflow execution
- **Document Event Trigger** (`document_event_trigger`): Responds to Frappe document events
- **Cron Trigger** (`cron_node`): Time-based scheduled execution
- **Email Trigger** (`email_trigger`): Triggered by incoming emails
- **WhatsApp Trigger** (`whatsapp_trigger`): Responds to WhatsApp messages
- **Personal WhatsApp Trigger** (`personal_whatsapp_trigger`): Personal WhatsApp account integration
- **ChatNext Assistant Trigger** (`chatnext_assistant_trigger`): ChatNext AI assistant events
- **Submit Assistant Trigger** (`on_submit_assistant_trigger`): Form submission events

### 2. Actions
Immediate execution nodes that perform operations:

- **Document Operations**
  - `create_doctype`: Create new documents
  - `update_doctype`: Update existing documents
  - `copy_doc_fields`: Copy fields between documents
  - `add_tags_to_doc`: Add tags to documents
  - `add_comment`: Add comments to documents
  - `assign_user`: Assign users to documents

- **Communication**
  - `send_mail`: Send email messages
  - `send_bulk_mail`: Send bulk emails
  - `reply_to_mail`: Reply to email threads
  - `send_notification`: Send system notifications

- **WhatsApp Integration**
  - `send_message_whatsapp`: Send text messages
  - `send_template_whatsapp`: Send template messages
  - `send_image_message_whatsapp`: Send images
  - `send_video_message_whatsapp`: Send videos
  - `send_audio_message_whatsapp`: Send audio
  - `send_file_message_whatsapp`: Send files

- **AI Integration**
  - `chatgpt_message`: Single ChatGPT prompt
  - `chatgpt_multi_prompt`: Multiple ChatGPT prompts
  - `text_intent_detection`: Detect text intent

- **Utility Actions**
  - `exec_python`: Execute Python code
  - `frappe_exec_dotted_path`: Execute Frappe functions
  - `call_api`: Make HTTP API calls
  - `file_to_ocr`: OCR file processing
  - `create_print_file`: Generate print files
  - `split_array`: Split array variables
  - `var_filter`: Filter variables

- **Meeting Integration**
  - `create_zoom_meet_link`: Create Zoom meetings
  - `create_google_meet_link`: Create Google Meet links

### 3. Awaiting Actions
Actions that execute then wait for events:

- **User Input**
  - `chatnext_assistant_text_question`: Wait for text input
  - `chatnext_assistant_question_single_choice`: Single choice selection
  - `chatnext_assistant_form_question`: Form submission
  - `chatnext_assistant_multi_actions`: Multiple action choices
  - `chatnext_assistant_document_approval`: Document approval

- **WhatsApp Questions**
  - `whatsapp_question_ai_qa_agent`: AI-powered Q&A
  - `whatsapp_question_boolean`: Yes/No questions
  - `whatsapp_question_email`: Email collection
  - `whatsapp_question_mobile`: Mobile number collection
  - `whatsapp_question_single_choice`: Choice selection
  - `whatsapp_question_image`: Image collection
  - `whatsapp_question_video`: Video collection
  - `whatsapp_question_audio`: Audio collection
  - `whatsapp_question_file`: File collection

- **Email Awaiting**
  - `on_email_reply`: Wait for email reply
  - `on_email_seen`: Wait for email read receipt

- **Time-Based**
  - `wait_node`: Simple wait
  - `wait_till_date`: Wait until specific date
  - `wait_for_nodes_to_complete`: Wait for parallel nodes

## Workflow Execution

### Execution Process

1. **Trigger Activation**: Workflow starts from a trigger node
2. **Task Creation**: System creates tasks for connected action nodes
3. **Task Execution**: Tasks execute in order based on priority
4. **Variable Management**: Variables updated and passed between nodes
5. **Error Handling**: Errors caught and error flow executed if defined
6. **Completion**: Workflow marked as finished when all tasks complete

### Task States

- `PENDING`: Task created but not started
- `EXECUTING`: Currently being processed
- `COMPLETED`: Successfully finished
- `FAILED`: Encountered error
- `CANCELLED`: Manually or programmatically cancelled

### Error Handling

Nodes can define error handlers using the `ON_ERROR_HANDLE_NAME` connection. When a node fails:
1. Error captured in variables
2. Error flow tasks created
3. Original error re-raised for logging

## Node Categories

### 1. ChatNext Assistant Nodes
Specialized nodes for ChatNext AI assistant interactions:
- Message display
- Question collection
- Document approval workflows
- UI actions
- Modal management

### 2. Personal WhatsApp Nodes
Personal WhatsApp account automation:
- Group management
- Session selection
- Media sending
- Poll creation
- Member management

### 3. Control Flow Nodes
- `stop_current_workflow`: Stop workflow execution
- `trigger_funnel`: Trigger another funnel
- `on_funnel_trigger`: Respond to funnel triggers
- `section_label`: Visual organization
- `text_label`: Documentation labels

## API Reference

### Key Functions

#### `execute_task(task)`
Main task execution function that:
- Validates task status
- Retrieves node configuration
- Executes node logic
- Updates workflow variables
- Creates child tasks
- Handles errors

#### `create_new_task(workflow, target_node_id, source_node_id, parent_task, task_info)`
Creates new tasks in the workflow execution queue.

#### `update_task_status(task, status, info)`
Updates task execution status and stores results.

#### `queue_execute_pending_tasks(at_front=False)`
Queues pending tasks for execution with rate limiting.

### Variable System

Variables are stored as JSON and support:
- Document references (`doc`)
- Event information (`event`)
- User context (`trigger_user_id`, `execute_current_workflow_as_user`)
- Custom data from node outputs (`variable_path_for_output`)
- Error information (`error`)

### FormIO Integration

Nodes use FormIO JSON schemas for configuration UIs, stored in `funnel_node.json`. These schemas define:
- Input fields
- Validation rules
- Default values
- UI components

## Best Practices

1. **Error Handling**: Always define error flows for critical paths
2. **Variable Naming**: Use descriptive variable names for clarity
3. **Priority Management**: Use appropriate priorities (0=high, 2=low)
4. **Testing**: Test workflows in isolation before production
5. **Documentation**: Use text_label nodes for workflow documentation
6. **Security**: Use proper user context for node execution

## Advanced Features

### Custom Nodes
Create custom nodes by:
1. Setting `is_custom: true` in Funnel Node
2. Implementing Python function at `python_function_dotted_path`
3. Defining FormIO schema for configuration

### Parallel Execution
Nodes can create multiple child tasks for parallel execution. Use `wait_for_nodes_to_complete` to synchronize.

### Dynamic Node Execution
Use `chatnext_dynamic_multi_actions` for runtime-determined action selection based on variables.

## Debugging

### Logging
- Task execution logs stored in `Funnel Task` documents
- Manual execution logs in `Funnel Manual Execution Logs`
- Error traces include full stack traces

### Monitoring
- Check workflow status in `Funnel Workflow`
- View task execution states
- Monitor execution delays in task info

## Security Considerations

1. **User Context**: Nodes can execute as specific users
2. **Permission Checks**: `can_execute` validation for workflows
3. **Funnel User**: Special system user for workflow execution
4. **Access Control**: Role-based permissions (Funnel Admin, System Manager)

---

**Last Updated:** 2025-09-14 11:58:01.382261
