<!-- Last Updated: 2024-08-30 20:32:51.773136 -->
# Reply to Email

## Overview
The Reply to Email node sends email replies within a workflow conversation thread. It maintains email context and threading, enabling automated email responses while preserving the conversation history.

## Category and Type
- **Category**: Email
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send automated email responses
- Maintain email conversation threads
- Reply to customer inquiries
- Send follow-up emails
- Acknowledge receipt of emails
- Provide automated support responses
- Continue email-based workflows
- Send status updates via email

## Configuration Fields

### Reply Configuration

#### Original Email
- **Field Type**: Text field (required)
- **Description**: Message ID or thread reference
- **Source**: From Email Trigger or previous email node

#### Reply Content
- **Field Type**: Rich text editor (required)
- **Description**: Email reply body
- **Supports**: HTML, variables, formatting

#### Subject Prefix
- **Field Type**: Text field
- **Default**: "Re: "
- **Description**: Prefix for reply subject

### Recipients

#### Reply To All
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Include all original recipients

#### Additional Recipients
- **Field Type**: Text field
- **Description**: Add CC/BCC recipients
- **Format**: Comma-separated emails

### Email Options

#### Include Original
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Quote original message in reply

#### Attachments
- **Field Type**: File selector
- **Description**: Files to attach to reply

#### Email Account
- **Field Type**: Select dropdown
- **Description**: Email account to send from
- **Default**: Default email account

## Variables Usage

### Input Variables
- `{{original_email_id}}`: Thread to reply to
- `{{reply_content}}`: Dynamic reply content
- `{{attachment_paths}}`: File paths to attach

### Output Variables
- `{{reply_message_id}}`: Sent reply message ID
- `{{reply_status}}`: Delivery status
- `{{thread_id}}`: Email thread identifier

## Common Use Cases

### 1. Auto-Acknowledgment
```
Reply Content: "We received your request and will respond within 24 hours."
Include Original: true
Auto-send on email receipt
```

### 2. Support Response
```
Reply Content: "Your ticket #{{ticket_id}} has been created."
Attachments: Support documentation
Reply To All: false
```

### 3. Order Confirmation
```
Reply Content: "Order #{{order_number}} confirmed. Delivery in 3-5 days."
Include invoice attachment
Maintain thread context
```

### 4. Approval Response
```
Reply Content: "Your request has been {{approval_status}}."
Include Original: true
Add manager in CC
```

### 5. Information Request
```
Reply Content: "Please provide the following information: {{required_fields}}"
Include form attachment
Track reply thread
```

## Best Practices

1. **Thread Preservation**: Maintain email threading
2. **Clear Content**: Write clear, concise replies
3. **Context Inclusion**: Include relevant original content
4. **Signature**: Include appropriate email signature
5. **Attachments**: Verify attachment sizes
6. **Testing**: Test with various email clients
7. **Error Handling**: Handle delivery failures

## Related Nodes
- **Email Trigger**: To receive emails
- **On Email Reply**: To wait for responses
- **Send Mail**: For new email threads
- **On Email Seen**: To track email opens

## Technical Notes
- Preserves email headers for threading
- Supports HTML and plain text
- Handles email encoding properly
- Maintains Reply-To headers
- Supports inline images
- Manages email signatures
- Tracks delivery status
- Implements retry on failure

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
