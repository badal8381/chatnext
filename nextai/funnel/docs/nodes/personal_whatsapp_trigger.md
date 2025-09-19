<!-- Last Updated: 2024-09-07 14:51:15.072407 -->
# Personal WhatsApp Trigger

## Overview
The Personal WhatsApp Trigger node initiates workflows from personal WhatsApp accounts using WhatsApp Web. It enables automation of personal WhatsApp conversations and message handling.

## Category and Type
- **Category**: Personal WhatsApp
- **Type**: Trigger
- **Element Type**: Trigger

## Configuration Fields

### Trigger Configuration

#### Session Selection
- **Field Type**: Select dropdown (required)
- **Description**: WhatsApp Web session to monitor
- **Source**: Connected WhatsApp sessions

#### Trigger Type
- **Field Type**: Select dropdown
- **Options**:
  - Any message
  - Specific contact
  - Group message
  - Keyword match

#### Contact Filter
- **Field Type**: Text field
- **Visible When**: Type = "Specific contact"
- **Description**: Phone number or contact name

#### Keyword Filter
- **Field Type**: Text field
- **Visible When**: Type = "Keyword match"
- **Description**: Keywords to trigger on

## Variables Usage

### Output Variables
- `{{message_text}}`: Received message content
- `{{sender_number}}`: Sender's phone number
- `{{sender_name}}`: Sender's contact name
- `{{is_group}}`: Boolean for group message
- `{{group_name}}`: Group name if applicable
- `{{message_time}}`: Message timestamp

## Common Use Cases

### 1. Personal Assistant
Monitor messages for task keywords and create reminders

### 2. Auto-Response
Send automated responses when unavailable

### 3. Message Backup
Archive important messages automatically

### 4. Group Monitoring
Track specific group conversations

## Best Practices

1. **Session Management**: Keep WhatsApp Web connected
2. **Privacy**: Respect message privacy
3. **Rate Limiting**: Avoid spam-like behavior
4. **Error Handling**: Handle disconnections
5. **Testing**: Test with test contacts first

## Technical Notes
- Requires WhatsApp Web session
- Uses browser automation
- Maintains session persistence
- Handles reconnection automatically
- Supports media messages
- Monitors real-time messages

---

**Last Updated:** September 07, 2024 at 02:51:15 PM
