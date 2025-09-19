# Funnel Trigger Nodes Documentation

## Overview

Triggers are the starting points of workflows in the Funnel system. They respond to various events and initiate workflow execution by creating tasks for connected action nodes.

## Trigger Types

### 1. Manual Trigger (`manual_trigger`)

**Purpose**: User-initiated workflow execution

**Location**: `triggers/on_manual_trigger.py`

**Function**: `trigger(trigger_name, doctype, doctype_name, variables=None)`

**Parameters**:
- `trigger_name`: Name of the Funnel Definition
- `doctype`: Target document type
- `doctype_name`: Target document name
- `variables`: Additional variables to pass to workflow

**Process**:
1. Validates user permissions via `can_execute()`
2. Creates Funnel Manual Execution Log
3. Creates new Funnel Workflow with variables
4. Creates tasks for connected action nodes
5. Queues task execution

**Variables Set**:
- `doc`: Document as dict
- `event`: "manual_trigger"
- `trigger_user_id`: User who triggered workflow
- Additional custom variables passed

---

### 2. Document Event Trigger (`document_event_trigger`)

**Purpose**: Responds to Frappe document lifecycle events

**Location**: `triggers/on_doctype_events.py`

**Events Supported**:
- `before_insert`
- `after_insert`
- `before_save`
- `after_save`
- `before_submit`
- `after_submit`
- `before_cancel`
- `after_cancel`
- `before_delete`
- `after_delete`
- `on_update`
- `on_change`
- `on_trash`

**Configuration**:
- Set in Funnel Definition with doctype and event type
- Can filter by document conditions

**Variables Set**:
- `doc`: Document triggering the event
- `event`: Event type (e.g., "after_save")
- `old_doc`: Previous document state (for update events)
- `trigger_user_id`: User who triggered the event

---

### 3. Cron Trigger (`cron_node`)

**Purpose**: Time-based scheduled workflow execution

**Location**: `triggers/on_cron_trigger.py`

**Scheduling Options**:
- Minute-based (every X minutes)
- Hourly
- Daily at specific time
- Weekly on specific days
- Monthly on specific dates
- Custom cron expressions

**Function**: `on_cron_trigger()`

**Process**:
1. Called by Frappe scheduler
2. Checks all active cron-based Funnel Definitions
3. Creates workflows for matching schedules
4. Queues task execution with high priority

**Variables Set**:
- `event`: "cron_trigger"
- `trigger_time`: Timestamp of trigger
- `schedule`: Cron schedule that triggered

---

### 4. Email Trigger (`email_trigger`)

**Purpose**: Triggered by incoming emails

**Location**: `triggers/email_trigger.py`

**Configuration**:
- Email account to monitor
- Sender filters
- Subject filters
- Body content filters

**Variables Set**:
- `email`: Email document as dict
- `sender`: Sender email address
- `subject`: Email subject
- `body`: Email body content
- `attachments`: List of attachments
- `event`: "email_trigger"

**Features**:
- Can process attachments
- Supports regex pattern matching
- Can trigger on specific email accounts

---

### 5. WhatsApp Trigger (`whatsapp_trigger`)

**Purpose**: Responds to WhatsApp Business API messages

**Location**: `triggers/whatsapp_trigger.py`

**Message Types**:
- Text messages
- Media messages (images, videos, documents)
- Location messages
- Contact cards
- Button responses
- List responses

**Variables Set**:
- `message`: Full message object
- `from`: Sender WhatsApp number
- `message_type`: Type of message
- `text`: Text content (if applicable)
- `media_url`: Media URL (if applicable)
- `event`: "whatsapp_trigger"
- `contact_name`: Associated contact

**Features**:
- Automatic contact creation/linking
- Media download and processing
- Message status tracking

---

### 6. Personal WhatsApp Trigger (`personal_whatsapp_trigger`)

**Purpose**: Integration with personal WhatsApp accounts

**Location**: `triggers/personal_whatsapp_trigger.py`

**Subtypes**:
- `personal_whatsapp_message_action_trigger`: Message-based triggers

**Requirements**:
- WhatsApp Web session
- QR code authentication
- Session management

**Variables Set**:
- `message`: Message content
- `from`: Sender number/name
- `chat_id`: Chat/Group ID
- `is_group`: Boolean for group messages
- `event`: "personal_whatsapp_trigger"

**Features**:
- Group message support
- Media handling
- Session persistence

---

### 7. ChatNext Assistant Trigger (`chatnext_assistant_trigger`)

**Purpose**: Triggered by ChatNext AI assistant interactions

**Location**: `triggers/chatnext_assistant_trigger.py`

**Trigger Events**:
- User queries
- Assistant responses
- Conversation milestones
- Error conditions

**Variables Set**:
- `query`: User query
- `context`: Conversation context
- `session_id`: Chat session ID
- `user_id`: User identifier
- `event`: "assistant_trigger"

**Features**:
- Context preservation
- Multi-turn conversation support
- Intent detection integration

---

### 8. ChatNext Assistant Public Trigger (`chatnext_assistant_public_trigger`)

**Purpose**: Public/unauthenticated ChatNext assistant interactions

**Location**: `triggers/chatnext_assistant_public_trigger.py`

**Differences from Regular Assistant Trigger**:
- No authentication required
- Limited context access
- Public data only
- Rate limiting applied

**Variables Set**:
- `query`: User query
- `session_id`: Anonymous session ID
- `event`: "assistant_public_trigger"
- `ip_address`: Client IP for rate limiting

---

### 9. Submit Assistant Trigger (`on_submit_assistant_trigger`)

**Purpose**: Triggered when forms are submitted through ChatNext assistant

**Location**: `triggers/on_submit_assistant_trigger.py`

**Form Types**:
- Custom forms
- Document creation forms
- Approval forms
- Survey forms

**Variables Set**:
- `form_data`: Submitted form data as dict
- `form_id`: Form identifier
- `user_id`: Submitting user
- `event`: "form_submit_trigger"
- `validation_status`: Form validation result

**Features**:
- Form validation
- File upload handling
- Multi-step form support

---

## Trigger Configuration

### Common Configuration Fields

All triggers share common configuration options:

1. **Name**: Unique trigger identifier
2. **Enabled**: Active/inactive status
3. **Priority**: Execution priority (0-2)
4. **Conditions**: Filter conditions for trigger activation
5. **Variables**: Default variables to set
6. **Error Handler**: Error flow configuration

### Trigger Registration

Triggers are registered in the Funnel system through:

1. **Funnel Definition**: Defines trigger configuration
2. **Funnel Published**: Active published version
3. **Funnel Node**: Node definition with FormIO schema

### Trigger Execution Flow

```
Event Occurs
    ↓
Check Active Triggers
    ↓
Evaluate Conditions
    ↓
Create Workflow
    ↓
Set Variables
    ↓
Create Initial Tasks
    ↓
Queue Execution
```

## Best Practices

### 1. Permission Checks
Always validate permissions before trigger execution:
```python
if not can_execute(published_funnel.funnel):
    raise frappe.PermissionError
```

### 2. Variable Initialization
Set all required variables at trigger time:
```python
variables = {
    "doc": doc.as_dict(),
    "event": "trigger_type",
    "trigger_user_id": frappe.session.user,
    **custom_variables
}
```

### 3. Error Handling
Implement robust error handling:
```python
try:
    # Trigger logic
except Exception as e:
    # Log error
    # Create error workflow if configured
    raise
```

### 4. Performance Optimization
- Use appropriate queue priorities
- Batch create tasks when possible
- Minimize database queries in triggers

### 5. Logging
Create execution logs for debugging:
```python
log_doc = frappe.get_doc({
    "doctype": "Funnel Manual Execution Logs",
    "time_and_date": frappe.utils.now_datetime(),
    "funnel_definition": trigger_name,
    "variables": json.dumps(variables),
    "funnel": published_funnel.name
})
log_doc.insert(ignore_permissions=True)
```

## Security Considerations

1. **Authentication**: Validate user permissions
2. **Input Validation**: Sanitize all trigger inputs
3. **Rate Limiting**: Implement for public triggers
4. **Session Management**: Use Funnel User for execution
5. **Data Access**: Respect document permissions

## Debugging Triggers

### 1. Check Trigger Registration
```python
# Verify trigger is active
trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)
published = frappe.get_doc("Funnel Published", trigger_doc.parent)
```

### 2. Monitor Execution Logs
- Check `Funnel Manual Execution Logs`
- Review `Funnel Workflow` creation
- Track `Funnel Task` generation

### 3. Test Conditions
Verify trigger conditions are met:
- Document state matches
- User has permissions
- Time conditions satisfied
- External service available

## Advanced Features

### 1. Conditional Triggers
Use conditions to filter when triggers activate:
```python
if evaluate_conditions(trigger_conditions, variables):
    create_workflow()
```

### 2. Multi-Trigger Workflows
Workflows can have multiple trigger points:
- Different events start same workflow
- Merge points for parallel triggers
- Conditional trigger selection

### 3. Trigger Chaining
Triggers can initiate other triggers:
- Use `trigger_funnel` action
- Pass variables between triggers
- Create trigger cascades

### 4. External Integrations
Triggers can integrate with external services:
- Webhooks
- API callbacks
- Message queues
- Real-time events

## Common Issues and Solutions

### Issue: Trigger Not Firing
**Solutions**:
1. Check trigger is enabled
2. Verify conditions are met
3. Ensure user has permissions
4. Check scheduler is running (for cron)

### Issue: Duplicate Triggers
**Solutions**:
1. Implement idempotency checks
2. Use trigger deduplication
3. Add cooldown periods

### Issue: Performance Problems
**Solutions**:
1. Optimize condition evaluation
2. Use appropriate queue priorities
3. Batch task creation
4. Add caching where appropriate

---

**Last Updated:** 2025-09-14 11:58:01.382261
