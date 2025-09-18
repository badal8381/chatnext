<!-- Last Updated: 2024-08-30 20:32:51.829958 -->
# On WhatsApp Reply

## Overview
The On WhatsApp Reply node waits for a WhatsApp message reply and continues the workflow when received. It pauses execution until the user responds to a previous message, enabling conversational workflows and interactive WhatsApp bots.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## When to Use It
Use this node when you need to:
- Wait for user responses
- Build conversational flows
- Implement interactive menus
- Collect free-form feedback
- Handle message threads
- Create Q&A sequences
- Process user confirmations
- Manage conversation state

## Configuration Fields

### Wait Configuration

#### Timeout
- **Field Type**: Number field
- **Default**: 30 minutes
- **Description**: Maximum wait time for reply
- **Unit**: Minutes

#### Timeout Action
- **Field Type**: Select dropdown
- **Options**:
  - Continue workflow
  - Stop workflow
  - Send reminder
- **Default**: Continue workflow

### Reply Handling

#### Accept Any Reply
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Accept any message as valid reply

#### Expected Pattern
- **Field Type**: Text field
- **Visible When**: Accept Any Reply = false
- **Description**: Regex pattern to match

#### Case Sensitive
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Case-sensitive matching

### Output Configuration

#### Reply Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store reply content

#### Extract Media
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Extract media from reply if present

## Variables Usage

### Input Variables
- `{{conversation_id}}`: Current conversation context
- `{{expected_sender}}`: Specific sender to wait for

### Output Variables
- `{{reply_variable}}`: Reply message content
- `{{reply_type}}`: Type of reply (text/image/document)
- `{{reply_media}}`: Media attachment if present
- `{{reply_timestamp}}`: When reply was received
- `{{timeout_occurred}}`: Whether timeout was reached

## Common Use Cases

### 1. Confirmation Flow
```
Previous: "Confirm order? Reply YES or NO"
Wait for reply matching: YES|NO
Timeout: 10 minutes
Route based on response
```

### 2. Feedback Collection
```
Previous: "How was your experience?"
Accept Any Reply: true
Reply Variable: customer_feedback
Store feedback for analysis
```

### 3. Multi-step Form
```
Previous: "What's your address?"
Wait for any reply
Reply Variable: user_address
Continue to next question
```

### 4. Menu Navigation
```
Previous: "Reply 1 for Sales, 2 for Support"
Expected Pattern: ^[12]$
Route to appropriate department
```

### 5. Document Collection
```
Previous: "Please send your documents"
Extract Media: true
Wait for media message
Process received files
```

## Best Practices

1. **Clear Instructions**: Tell users what to reply
2. **Timeout Planning**: Set appropriate timeouts
3. **Reminder Messages**: Send reminders before timeout
4. **Pattern Design**: Use simple patterns for validation
5. **Error Handling**: Plan for unexpected replies
6. **Context Preservation**: Maintain conversation context
7. **Media Handling**: Check for media attachments
8. **Testing**: Test various reply scenarios

## Related Nodes
- **Send Message WhatsApp**: To send initial message
- **WhatsApp Trigger**: For new conversation triggers
- **WhatsApp Question Raw**: For structured questions
- **Variable Filter**: To process replies

## Technical Notes
- Maintains session state during wait
- Handles multiple message types
- Supports media attachments
- Preserves message threading
- Implements retry mechanisms
- Tracks conversation history
- Handles offline scenarios
- Supports quick replies

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
