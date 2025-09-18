# Funnel Awaiting Action Nodes Documentation

## Overview

Awaiting Action nodes are special nodes that execute an action and then wait for an external event or user input before proceeding. They create a pause point in the workflow until specific conditions are met.

## Architecture

Awaiting actions follow a two-phase execution pattern:

1. **Initial Execution**: Perform the action (e.g., send a question)
2. **Wait Phase**: Pause workflow until response/event occurs
3. **Resume**: Continue workflow with received data

## Awaiting Action Categories

### 1. User Input Actions

#### `chatnext_assistant_text_question`
**Purpose**: Ask for text input from user

**Location**: `awaiting_actions/chatnext_assistant_text_question.py`

**Configuration**:
- `question`: Question text
- `placeholder`: Input placeholder
- `validation`: Input validation rules
- `required`: Is response required
- `timeout`: Response timeout

**Wait For**: User text input

**Returns**:
```python
{
    "result": {
        "answer": user_input,
        "answered_at": timestamp
    }
}
```

---

#### `chatnext_assistant_question_single_choice`
**Purpose**: Present single-choice question

**Location**: `awaiting_actions/chatnext_assistant_question_single_choice.py`

**Configuration**:
- `question`: Question text
- `options`: Choice options array
- `default`: Default selection
- `required`: Is selection required

**Options Format**:
```json
[
    {"label": "Option 1", "value": "opt1"},
    {"label": "Option 2", "value": "opt2"}
]
```

**Wait For**: User selection

---

#### `chatnext_assistant_form_question`
**Purpose**: Display form for data collection

**Location**: `awaiting_actions/chatnext_assistant_form_question.py`

**Configuration**:
- `form_schema`: FormIO schema
- `title`: Form title
- `description`: Form description
- `validation`: Form validation rules

**Features**:
- Complex form layouts
- Field validation
- File uploads
- Conditional fields

**Wait For**: Form submission

---

#### `chatnext_assistant_multi_actions`
**Purpose**: Present multiple action choices

**Location**: `awaiting_actions/chatnext_assistant_multi_actions.py`

**Configuration**:
- `title`: Action prompt
- `actions`: Available actions
- `allow_multiple`: Multiple selection
- `required`: Must select at least one

**Action Structure**:
```json
{
    "actions": [
        {
            "label": "Approve",
            "value": "approve",
            "style": "primary",
            "icon": "check"
        },
        {
            "label": "Reject",
            "value": "reject",
            "style": "danger",
            "icon": "times"
        }
    ]
}
```

**Wait For**: Action selection

---

#### `chatnext_assistant_document_approval`
**Purpose**: Document approval workflow

**Location**: `awaiting_actions/chatnext_assistant_document_approval.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name
- `approval_fields`: Fields to display
- `approval_actions`: Available actions
- `comments_required`: Require comments

**Approval Actions**:
- Approve
- Reject
- Request Changes
- Delegate

**Wait For**: Approval decision

---

### 2. WhatsApp Question Actions

#### `whatsapp_question_ai_qa_agent`
**Purpose**: AI-powered Q&A via WhatsApp

**Location**: `awaiting_actions/whatsapp_question_ai_qa_agent.py`

**Configuration**:
- `system_prompt`: AI context
- `initial_message`: Opening message
- `max_exchanges`: Conversation limit
- `end_keywords`: Conversation end triggers

**Features**:
- Natural language processing
- Context preservation
- Multi-turn conversation
- Intent detection

**Wait For**: User responses

---

#### `whatsapp_question_boolean`
**Purpose**: Yes/No questions via WhatsApp

**Location**: `awaiting_actions/whatsapp_question_boolean.py`

**Configuration**:
- `question`: Question text
- `yes_label`: Yes button label
- `no_label`: No button label
- `use_buttons`: Use interactive buttons

**Wait For**: Boolean response

---

#### `whatsapp_question_email`
**Purpose**: Collect email addresses

**Location**: `awaiting_actions/whatsapp_question_email.py`

**Configuration**:
- `prompt`: Email request message
- `validation_message`: Invalid email message
- `confirmation`: Send confirmation

**Validation**:
- Email format validation
- Domain verification
- Duplicate checking

**Wait For**: Valid email address

---

#### `whatsapp_question_mobile`
**Purpose**: Collect mobile numbers

**Location**: `awaiting_actions/whatsapp_question_mobile.py`

**Configuration**:
- `prompt`: Number request message
- `country_code`: Default country code
- `validation`: Number format validation

**Wait For**: Valid mobile number

---

#### `whatsapp_question_single_choice`
**Purpose**: Single choice selection

**Location**: `awaiting_actions/whatsapp_question_single_choice.py`

**Configuration**:
- `question`: Question text
- `options`: Choice list
- `use_list`: Use interactive list
- `use_buttons`: Use button interface

**Interface Types**:
- Interactive buttons (max 3)
- Interactive list (max 10)
- Numbered text list

**Wait For**: Choice selection

---

#### `whatsapp_question_image`
**Purpose**: Request image from user

**Location**: `awaiting_actions/whatsapp_question_image.py`

**Configuration**:
- `prompt`: Image request message
- `max_size`: Maximum file size
- `formats`: Accepted formats

**Processing**:
- Download image
- Validate format
- Store in system
- Generate preview

**Wait For**: Image message

---

#### `whatsapp_question_video`
**Purpose**: Request video from user

**Location**: `awaiting_actions/whatsapp_question_video.py`

**Configuration**:
- `prompt`: Video request message
- `max_duration`: Maximum duration
- `max_size`: Maximum file size

**Wait For**: Video message

---

#### `whatsapp_question_audio`
**Purpose**: Request audio from user

**Location**: `awaiting_actions/whatsapp_question_audio.py`

**Configuration**:
- `prompt`: Audio request message
- `max_duration`: Maximum duration
- `transcribe`: Auto-transcribe audio

**Features**:
- Voice note support
- Audio file support
- Transcription integration

**Wait For**: Audio message

---

#### `whatsapp_question_file`
**Purpose**: Request document from user

**Location**: `awaiting_actions/whatsapp_question_file.py`

**Configuration**:
- `prompt`: File request message
- `allowed_types`: Accepted file types
- `max_size`: Maximum file size

**Supported Types**:
- PDF
- DOC/DOCX
- XLS/XLSX
- Images
- Text files

**Wait For**: File message

---

#### `whatsapp_question_raw`
**Purpose**: Collect any WhatsApp message type

**Location**: `awaiting_actions/whatsapp_question_raw.py`

**Configuration**:
- `prompt`: Request message
- `accept_types`: Accepted message types
- `timeout`: Response timeout

**Wait For**: Any message type

---

### 3. Personal WhatsApp Actions

#### `personal_whatsapp_text_question`
**Purpose**: Text question via personal WhatsApp

**Location**: `awaiting_actions/personal_whatsapp_text_question.py`

**Configuration**:
- `to`: Recipient number/chat
- `question`: Question text
- `session`: WhatsApp session

**Wait For**: Text response

---

#### `personal_whatsapp_ai_qa_agent`
**Purpose**: AI Q&A via personal WhatsApp

**Location**: `awaiting_actions/personal_whatsapp_ai_qa_agent.py`

**Configuration**:
- `to`: Recipient
- `system_prompt`: AI context
- `session`: WhatsApp session

**Features**:
- Personal account integration
- Group support
- Media handling

**Wait For**: Conversation completion

---

### 4. Email Awaiting Actions

#### `on_email_reply`
**Purpose**: Wait for email reply

**Location**: `awaiting_actions/on_email_reply.py`

**Configuration**:
- `original_email`: Reference email
- `timeout`: Reply timeout
- `sender_filter`: Filter by sender
- `subject_filter`: Filter by subject

**Tracking**:
- Message-ID tracking
- Thread detection
- Reply parsing

**Wait For**: Email reply

**Returns**:
```python
{
    "result": {
        "reply_content": email_body,
        "sender": sender_email,
        "attachments": attachment_list
    }
}
```

---

#### `on_email_seen`
**Purpose**: Wait for email read receipt

**Location**: `awaiting_actions/on_email_seen.py`

**Configuration**:
- `email_name`: Sent email reference
- `timeout`: Tracking timeout

**Features**:
- Pixel tracking
- Read receipt support
- Open time tracking

**Wait For**: Email open event

---

### 5. Time-Based Awaiting Actions

#### `wait_node`
**Purpose**: Simple wait/delay node

**Location**: `awaiting_actions/wait_node.py`

**Configuration**:
- No configuration needed
- Immediately creates next tasks
- Used for workflow structure

**Special Behavior**:
- Doesn't actually wait
- Creates child tasks immediately
- Marks self as completed

---

#### `wait_till_date`
**Purpose**: Wait until specific date/time

**Location**: `awaiting_actions/wait_till_date.py`

**Configuration**:
- `wait_till`: Target datetime
- `timezone`: Timezone consideration
- `skip_weekends`: Skip weekend days
- `skip_holidays`: Skip holidays

**Features**:
- Absolute date waiting
- Relative date calculation
- Business day consideration

**Wait For**: Specified datetime

---

#### `wait_for_nodes_to_complete`
**Purpose**: Synchronize parallel branches

**Location**: `awaiting_actions/wait_for_nodes_to_complete.py`

**Configuration**:
- `node_ids`: Nodes to wait for
- `wait_mode`: ALL or ANY
- `timeout`: Maximum wait time

**Wait Modes**:
- ALL: Wait for all nodes
- ANY: Continue when any completes

**Wait For**: Node completion

---

### 6. Dynamic Actions

#### `chatnext_dynamic_multi_actions`
**Purpose**: Dynamic action selection

**Location**: `awaiting_actions/chatnext_dynamic_multi_actions.py`

**Configuration**:
- `action_source`: Variable containing actions
- `title`: Dynamic title
- `description`: Dynamic description

**Features**:
- Runtime action generation
- Variable-based options
- Conditional actions

**Wait For**: Dynamic action selection

---

### 7. ChatNext Assistant Trigger

#### `chatnext_assistant_trigger`
**Purpose**: Wait for assistant interaction

**Location**: `awaiting_actions/chatnext_assistant_trigger.py`

**Configuration**:
- `trigger_event`: Event to wait for
- `context_filter`: Context conditions
- `timeout`: Wait timeout

**Events**:
- User message
- Assistant response
- Session end
- Error occurrence

**Wait For**: Assistant event

---

### 8. ChatNext AI Q&A Agent

#### `chatnext_assistant_ai_qa_agent`
**Purpose**: AI-powered Q&A session

**Location**: `awaiting_actions/chatnext_assistant_ai_qa_agent.py`

**Configuration**:
- `system_prompt`: AI instructions
- `initial_message`: Opening message
- `end_conditions`: Completion triggers
- `max_turns`: Maximum exchanges

**Features**:
- Context-aware responses
- Multi-turn conversation
- Intent detection
- Session management

**Wait For**: Q&A completion

---

## Implementation Details

### Awaiting Action Lifecycle

1. **Initial Execution**:
```python
def action_name(action_node, variables):
    # Perform initial action
    send_message_or_prompt()

    # Store state for resumption
    save_awaiting_state()

    # Return with waiting flag
    return {
        "skip_task_creation": True,  # Don't create next tasks yet
        "skip_task_update": True,    # Keep task in waiting state
    }
```

2. **Event Handler**:
```python
def on_response_received(response_data):
    # Find waiting task
    task = find_waiting_task()

    # Process response
    result = process_response(response_data)

    # Update variables
    update_workflow_variables(result)

    # Create next tasks
    create_next_tasks()

    # Mark task complete
    complete_task()
```

### State Management

Awaiting actions maintain state through:

1. **Task State**: Task remains in "executing" state
2. **Workflow Variables**: Store waiting context
3. **External References**: Track external IDs (message IDs, session IDs)
4. **Timeout Handling**: Automatic timeout processing

### Response Handling

Responses are processed through:

1. **Webhooks**: External service callbacks
2. **Polling**: Periodic status checks
3. **Event Listeners**: System event monitoring
4. **Manual Triggers**: User actions

## Best Practices

### 1. Timeout Management
Always configure appropriate timeouts:
```python
timeout = node_data.get("timeout", 3600)  # Default 1 hour
schedule_timeout_handler(task_id, timeout)
```

### 2. State Persistence
Store sufficient state for resumption:
```python
awaiting_state = {
    "question_sent": True,
    "message_id": message_id,
    "start_time": now(),
    "expected_response": "text"
}
```

### 3. Error Recovery
Implement robust error handling:
```python
try:
    # Send question
except Exception as e:
    # Mark task failed
    # Trigger error flow
```

### 4. Response Validation
Validate responses before processing:
```python
def validate_response(response):
    if not response:
        return False
    if response_type != expected_type:
        return False
    return custom_validation(response)
```

### 5. User Experience
Provide clear feedback:
- Send confirmation of receipt
- Show waiting indicators
- Provide timeout warnings
- Allow cancellation

## Common Patterns

### 1. Retry on Invalid Input
```python
while not valid_response:
    send_question()
    response = wait_for_response()
    if validate(response):
        valid_response = response
    else:
        send_error_message()
```

### 2. Multi-Step Collection
Chain multiple awaiting actions:
```
Ask Name → Ask Email → Ask Phone → Confirm
```

### 3. Conditional Waiting
Wait based on conditions:
```python
if requires_approval:
    wait_for_approval()
else:
    proceed_immediately()
```

### 4. Parallel Waiting
Wait for multiple inputs:
```python
create_parallel_wait_tasks([
    "manager_approval",
    "finance_approval",
    "legal_approval"
])
wait_for_all_responses()
```

## Troubleshooting

### Issue: Response Not Received
**Checks**:
1. Webhook configured correctly
2. External service accessible
3. Response format valid
4. Task still in waiting state

### Issue: Timeout Not Working
**Checks**:
1. Scheduler running
2. Timeout value set
3. Timeout handler implemented
4. Task not already completed

### Issue: Wrong Response Processed
**Checks**:
1. Response validation logic
2. Message ID matching
3. Session management
4. Race condition handling

### Issue: State Lost
**Checks**:
1. State persistence implementation
2. Database transactions
3. Cache invalidation
4. Concurrent access handling

---

**Last Updated:** 2025-09-14 11:58:01.382261
