<!-- Last Updated: 2024-08-30 20:32:51.801242 -->
# On Email Reply

## Overview
The On Email Reply node waits for an email reply and continues the workflow when received. It pauses workflow execution until the recipient responds to a sent email, enabling interactive email-based workflows and conversation handling.

## Category and Type
- **Category**: Email
- **Type**: Awaiting Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Wait for customer responses
- Implement approval via email
- Collect feedback through email
- Handle email conversations
- Process email confirmations
- Implement email-based forms
- Create interactive email workflows
- Capture reply content for processing

## Configuration Fields

### Email Thread
- **Field Type**: Text field (required)
- **Description**: Email thread ID or message ID to monitor
- **Source**: From previous Send Mail node

### Timeout Settings

#### Wait Timeout
- **Field Type**: Number field
- **Description**: Maximum time to wait for reply
- **Unit**: Hours/Days
- **Default**: 48 hours

#### Timeout Action
- **Field Type**: Select dropdown
- **Options**:
  - Continue anyway
  - Stop workflow
  - Trigger timeout branch
- **Default**: Continue anyway

### Reply Filters

#### Expected Sender
- **Field Type**: Text field (optional)
- **Description**: Only accept replies from specific sender

#### Subject Contains
- **Field Type**: Text field (optional)
- **Description**: Required text in reply subject

#### Body Contains
- **Field Type**: Text field (optional)
- **Description**: Required keywords in reply body

### Processing Options

#### Extract Reply Only
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Extract only new reply content (remove quoted text)

#### Parse Reply Format
- **Field Type**: Select dropdown
- **Options**:
  - Plain text
  - Structured (JSON/XML)
  - Key-value pairs
- **Default**: Plain text

## Variables Usage

### Input Variables
- `{{email_thread_id}}`: Thread to monitor
- `{{expected_sender}}`: Expected reply sender

### Output Variables
- `{{reply_received}}`: Boolean - whether reply was received
- `{{reply_from}}`: Sender of the reply
- `{{reply_subject}}`: Reply subject line
- `{{reply_body}}`: Reply body content
- `{{reply_date}}`: When reply was received
- `{{reply_attachments}}`: Any attachments in reply
- `{{timeout_occurred}}`: Whether timeout was reached

## Common Use Cases

### 1. Approval Workflow
```
Email Thread: {{approval_email_id}}
Expected Sender: {{approver_email}}
Body Contains: "APPROVED" or "REJECTED"
Timeout: 24 hours
```

### 2. Customer Feedback Collection
```
Email Thread: {{feedback_request_id}}
Wait Timeout: 72 hours
Extract Reply Only: true
Parse Format: Plain text
```

### 3. Order Confirmation
```
Email Thread: {{order_email_id}}
Body Contains: "CONFIRM"
Timeout: 4 hours
Timeout Action: Stop workflow
```

### 4. Support Ticket Update
```
Email Thread: {{ticket_email_thread}}
Extract Reply Only: true
Parse Format: Plain text
Continue on any reply
```

### 5. Email-based Form
```
Email Thread: {{form_email_id}}
Parse Format: Key-value pairs
Expected format: "Name: value"
```

## Best Practices

1. **Timeout Planning**: Set reasonable timeout periods
2. **Clear Instructions**: Send clear reply instructions
3. **Reply Parsing**: Handle various reply formats
4. **Error Handling**: Plan for no-reply scenarios
5. **Thread Tracking**: Maintain email thread integrity
6. **Spam Filtering**: Consider spam/auto-replies
7. **Multiple Recipients**: Handle reply-all scenarios
8. **Testing**: Test with different email clients

## Related Nodes
- **Send Mail**: To send initial email
- **Email Trigger**: For new email triggers
- **Reply to Mail**: To send responses
- **On Email Seen**: To track email opens
- **Variable Filter**: To parse reply content

## Technical Notes
- Monitors email account continuously
- Maintains thread context
- Handles email client variations
- Strips email signatures
- Removes quoted content
- Supports HTML and plain text
- Manages email encoding
- Preserves workflow state during wait

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
