# Funnel Action Nodes Documentation

## Overview

Action nodes are immediate execution nodes that perform operations without waiting for external events. They execute synchronously and pass control to the next connected nodes upon completion.

## Action Categories

### 1. Document Operations

#### `create_doctype`
**Purpose**: Create new Frappe documents

**Location**: `actions/create_doctype.py`

**Configuration**:
- `docTypeJson`: JSON string with document data
- Supports variable substitution

**Function**: `create_doctype(action_node, variables)`

**Returns**:
```python
{
    "result": new_doc.as_dict()
}
```

**Example Configuration**:
```json
{
    "docTypeJson": "{\"doctype\": \"Task\", \"subject\": \"{{task_subject}}\", \"description\": \"{{task_description}}\"}"
}
```

---

#### `update_doctype`
**Purpose**: Update existing Frappe documents

**Location**: `actions/update_doctype.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name (supports variables)
- `updates`: JSON with field updates

**Features**:
- Partial updates
- Variable substitution
- Permission checks

---

#### `copy_doc_fields`
**Purpose**: Copy fields between documents

**Location**: `actions/copy_doc_fields.py`

**Configuration**:
- `source_doctype`: Source document type
- `source_name`: Source document name
- `target_doctype`: Target document type
- `target_name`: Target document name
- `field_mappings`: Field mapping configuration

---

#### `data_to_doc`
**Purpose**: Transform data into document

**Location**: `actions/data_to_doc.py`

**Features**:
- Data transformation
- Field mapping
- Validation
- Bulk creation support

---

#### `add_tags_to_doc`
**Purpose**: Add tags to documents

**Location**: `actions/add_tags_to_doc.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name
- `tags`: Comma-separated tags or array

---

#### `add_comment`
**Purpose**: Add comments to documents

**Location**: `actions/add_comment.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name
- `comment_type`: Comment, Like, Info, etc.
- `content`: Comment content

---

#### `assign_user`
**Purpose**: Assign users to documents

**Location**: `actions/assign_user.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name
- `assign_to`: User email or array of emails
- `description`: Assignment description
- `notify`: Send notification (boolean)

---

### 2. Communication Actions

#### `send_mail`
**Purpose**: Send email messages

**Location**: `actions/send_mail.py`

**Configuration**:
- `recipients`: Email addresses (comma-separated or array)
- `subject`: Email subject
- `content`: Email body (HTML supported)
- `cc`: CC recipients
- `bcc`: BCC recipients
- `attachments`: File attachments

**Features**:
- Template support
- Variable substitution
- Attachment handling
- Email queue integration

---

#### `send_bulk_mail`
**Purpose**: Send bulk emails efficiently

**Location**: `actions/send_bulk_mail.py`

**Configuration**:
- `recipient_list`: List of recipients
- `template`: Email template
- `personalization`: Per-recipient variables
- `batch_size`: Emails per batch

**Features**:
- Rate limiting
- Bounce handling
- Unsubscribe management
- Analytics tracking

---

#### `reply_to_mail`
**Purpose**: Reply to email threads

**Location**: `actions/reply_to_mail.py`

**Configuration**:
- `communication_name`: Original email reference
- `content`: Reply content
- `cc`: Additional CC recipients

---

#### `send_notification`
**Purpose**: Send system notifications

**Location**: `actions/send_notification.py`

**Configuration**:
- `recipients`: User list
- `subject`: Notification subject
- `message`: Notification content
- `document_type`: Related document type
- `document_name`: Related document

**Channels**:
- System notifications
- Email
- SMS (if configured)
- Push notifications

---

### 3. WhatsApp Actions

#### `send_message_whatsapp`
**Purpose**: Send WhatsApp text messages

**Location**: `actions/send_message_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `message`: Text message content
- `preview_url`: Enable URL preview

**Features**:
- Message formatting
- Emoji support
- Link preview
- Delivery status tracking

---

#### `send_template_whatsapp`
**Purpose**: Send pre-approved WhatsApp templates

**Location**: `actions/send_template_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `template_name`: Approved template ID
- `language_code`: Template language
- `components`: Template parameters

**Template Types**:
- Text templates
- Media templates
- Interactive templates
- Call-to-action templates

---

#### `send_image_message_whatsapp`
**Purpose**: Send images via WhatsApp

**Location**: `actions/send_image_message_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `image_url`: Image URL or file path
- `caption`: Optional image caption

---

#### `send_video_message_whatsapp`
**Purpose**: Send videos via WhatsApp

**Location**: `actions/send_video_message_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `video_url`: Video URL or file path
- `caption`: Optional video caption

---

#### `send_audio_message_whatsapp`
**Purpose**: Send audio messages

**Location**: `actions/send_audio_message_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `audio_url`: Audio URL or file path

---

#### `send_file_message_whatsapp`
**Purpose**: Send documents via WhatsApp

**Location**: `actions/send_file_message_whatsapp.py`

**Configuration**:
- `to`: Recipient phone number
- `file_url`: Document URL or file path
- `filename`: Display filename

---

### 4. AI Integration Actions

#### `chatgpt_message`
**Purpose**: Single ChatGPT prompt execution

**Location**: `actions/chatgpt_message.py`

**Configuration**:
- `prompt`: GPT prompt with variables
- `model`: GPT model selection
- `temperature`: Response randomness (0-1)
- `max_tokens`: Response length limit
- `system_prompt`: System context

**Returns**:
```python
{
    "result": {
        "response": ai_response,
        "usage": token_usage
    }
}
```

---

#### `chatgpt_multi_prompt`
**Purpose**: Execute multiple ChatGPT prompts

**Location**: `actions/chatgpt_multi_prompt.py`

**Configuration**:
- `prompts`: Array of prompts
- `combine_responses`: Merge results
- `sequential`: Execute in order

**Features**:
- Batch processing
- Context preservation
- Response aggregation

---

#### `text_intent_detection`
**Purpose**: Detect intent from text

**Location**: `actions/text_intent_detection.py`

**Configuration**:
- `text`: Input text
- `intents`: Possible intents list
- `confidence_threshold`: Minimum confidence

**Returns**:
```python
{
    "result": {
        "intent": detected_intent,
        "confidence": confidence_score,
        "entities": extracted_entities
    }
}
```

---

### 5. Utility Actions

#### `exec_python`
**Purpose**: Execute Python code

**Location**: `actions/exec_python.py`

**Configuration**:
- `code`: Python code to execute
- `timeout`: Execution timeout
- `safe_mode`: Restricted execution

**Variables Available**:
- `variables`: Workflow variables
- `frappe`: Frappe module
- `doc`: Current document

**Security**:
- Sandboxed execution
- Import restrictions
- Resource limits

---

#### `frappe_exec_dotted_path`
**Purpose**: Execute Frappe functions

**Location**: `actions/frappe_exec_dotted_path.py`

**Configuration**:
- `method`: Dotted path to function
- `args`: Function arguments
- `kwargs`: Keyword arguments

**Example**:
```json
{
    "method": "frappe.utils.now_datetime",
    "args": [],
    "kwargs": {}
}
```

---

#### `call_api`
**Purpose**: Make HTTP API calls

**Location**: `actions/call_api.py`

**Configuration**:
- `url`: API endpoint
- `method`: HTTP method (GET, POST, etc.)
- `headers`: Request headers
- `body`: Request body
- `timeout`: Request timeout

**Features**:
- Authentication support
- Response parsing
- Error handling
- Retry logic

---

#### `file_to_ocr`
**Purpose**: Extract text from images/PDFs

**Location**: `actions/file_to_ocr.py`

**Configuration**:
- `file_url`: File URL or path
- `language`: OCR language
- `enhance`: Image enhancement

**Returns**:
```python
{
    "result": {
        "text": extracted_text,
        "confidence": ocr_confidence
    }
}
```

---

#### `create_print_file`
**Purpose**: Generate print-ready files

**Location**: `actions/create_print_file.py`

**Configuration**:
- `doctype`: Document type
- `docname`: Document name
- `print_format`: Print format name
- `format`: Output format (PDF, HTML)

---

#### `split_array`
**Purpose**: Split arrays for parallel processing

**Location**: `actions/split_array.py`

**Configuration**:
- `array_variable`: Variable containing array
- `chunk_size`: Items per chunk
- `output_variable`: Variable for chunks

---

#### `var_filter`
**Purpose**: Filter and transform variables

**Location**: `actions/var_filter.py`

**Configuration**:
- `filter_expression`: Filter logic
- `transform`: Transformation rules
- `output_variable`: Result variable

---

### 6. Meeting Integration

#### `create_zoom_meet_link`
**Purpose**: Create Zoom meeting links

**Location**: `actions/create_zoom_meet_link.py`

**Configuration**:
- `topic`: Meeting topic
- `start_time`: Meeting start time
- `duration`: Duration in minutes
- `password`: Meeting password
- `settings`: Zoom meeting settings

**Returns**:
```python
{
    "result": {
        "join_url": meeting_url,
        "meeting_id": meeting_id,
        "password": meeting_password
    }
}
```

---

#### `create_google_meet_link`
**Purpose**: Create Google Meet links

**Location**: `actions/create_google_meet_link.py`

**Configuration**:
- `summary`: Meeting title
- `start_time`: Start time
- `end_time`: End time
- `attendees`: Email list

---

### 7. Control Flow Actions

#### `stop_current_workflow`
**Purpose**: Stop workflow execution

**Location**: `actions/stop_current_workflow.py`

**Configuration**:
- `reason`: Stop reason
- `cleanup`: Cleanup actions

**Effects**:
- Marks workflow as stopped
- Cancels pending tasks
- Executes cleanup

---

#### `trigger_funnel`
**Purpose**: Trigger another funnel

**Location**: `actions/trigger_funnel.py`

**Configuration**:
- `funnel_name`: Target funnel
- `variables`: Variables to pass
- `wait_for_completion`: Synchronous execution

---

#### `create_funnel_trigger_link`
**Purpose**: Create triggerable funnel links

**Location**: `actions/create_funnel_trigger_link.py`

**Configuration**:
- `funnel_name`: Target funnel
- `expiry`: Link expiry time
- `single_use`: One-time use link

---

### 8. Personal WhatsApp Actions

#### `personal_whatsapp_send_message`
**Purpose**: Send messages via personal WhatsApp

**Location**: `actions/personal_whatsapp_send_message.py`

**Configuration**:
- `to`: Recipient number/chat ID
- `message`: Message content
- `session`: WhatsApp session

---

#### `personal_whatsapp_create_group`
**Purpose**: Create WhatsApp groups

**Location**: `actions/personal_whatsapp_create_group.py`

**Configuration**:
- `group_name`: Group name
- `participants`: Initial members
- `description`: Group description

---

#### `personal_whatsapp_send_media_file`
**Purpose**: Send media via personal WhatsApp

**Location**: `actions/personal_whatsapp_send_media_file.py`

**Configuration**:
- `to`: Recipient
- `file_path`: Media file path
- `caption`: Media caption

---

### 9. ChatNext Assistant Actions

#### `chatnext_assistant_message`
**Purpose**: Send messages to ChatNext assistant

**Location**: `actions/chatnext_assistant_message.py`

**Configuration**:
- `message`: Message content
- `format`: Message format (text, markdown, html)
- `buttons`: Action buttons

---

#### `chatnext_assistant_show_file`
**Purpose**: Display files in ChatNext

**Location**: `actions/chatnext_assistant_show_file.py`

**Configuration**:
- `file_url`: File to display
- `preview_type`: Preview format
- `description`: File description

---

#### `chatnext_assistant_ui_action`
**Purpose**: Trigger UI actions in ChatNext

**Location**: `actions/chatnext_assistant_ui_action.py`

**Configuration**:
- `action_type`: UI action type
- `parameters`: Action parameters
- `target`: Target element

---

#### `chatnext_assistant_close_modal`
**Purpose**: Close ChatNext modals

**Location**: `actions/chatnext_assistant_close_modal.py`

**Configuration**:
- `modal_id`: Modal to close
- `result`: Modal result data

---

### 10. Miscellaneous Actions

#### `set_chatbot_status`
**Purpose**: Enable/disable chatbot for contacts

**Location**: `actions/set_chatbot_status.py`

**Configuration**:
- `contact_name`: Contact identifier
- `enabled`: Boolean status

---

#### `send_fb_conversion_offline`
**Purpose**: Send offline Facebook conversions

**Location**: `actions/send_fb_conversion_offline.py`

**Configuration**:
- `event_name`: Conversion event
- `event_time`: Event timestamp
- `user_data`: User information
- `custom_data`: Additional data

---

#### `fetch_approval_matrix`
**Purpose**: Get approval hierarchy

**Location**: `actions/fetch_approval_matrix.py`

**Configuration**:
- `doctype`: Document type
- `amount`: Approval amount
- `department`: Department filter

---

## Action Return Format

All actions follow a standard return format:

```python
{
    "result": <action_result>,  # Main result data
    "source_handle_id": <handle>,  # Optional: specific output handle
    "skip_task_creation": False,  # Skip creating child tasks
    "skip_task_update": False,  # Skip updating task status
    "mark_as_cancelled": False,  # Mark task as cancelled
    "task_info": {},  # Additional task information
}
```

## Error Handling

Actions can define error handlers:

1. **Try-Catch**: Internal error handling
2. **Error Output**: Connect error handle for error flow
3. **Validation**: Input validation before execution

Example:
```python
def action(action_node, variables):
    try:
        # Action logic
        return {"result": success_data}
    except Exception as e:
        # Log error
        raise  # Re-raise for error flow
```

## Best Practices

1. **Variable Usage**: Always use `format_with_variables()` for dynamic content
2. **Validation**: Validate inputs before processing
3. **Idempotency**: Make actions idempotent where possible
4. **Logging**: Log important operations
5. **Performance**: Consider async for heavy operations
6. **Security**: Sanitize user inputs
7. **Error Messages**: Provide clear error messages

## Performance Considerations

1. **Batch Operations**: Use bulk operations when possible
2. **Caching**: Cache frequently used data
3. **Async Processing**: Use queues for time-consuming tasks
4. **Database Queries**: Optimize queries and use indexes
5. **API Calls**: Implement rate limiting and retries

---

**Last Updated:** 2025-09-14 11:58:01.382261
