<!-- Last Updated: 2024-09-07 14:51:15.024956 -->
# Personal WhatsApp Send Message

## Overview
The Personal WhatsApp Send Message node sends messages from personal WhatsApp accounts via WhatsApp Web. It enables automated messaging from personal accounts for various automation scenarios.

## Category and Type
- **Category**: Personal WhatsApp
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Message Configuration

#### Recipient
- **Field Type**: Text field (required)
- **Description**: Phone number or contact name
- **Format**: +1234567890 or "Contact Name"

#### Message Text
- **Field Type**: Textarea (required)
- **Description**: Message content to send
- **Supports**: Variables, emojis

#### Session
- **Field Type**: Select dropdown (required)
- **Description**: WhatsApp Web session to use

### Send Options

#### Typing Delay
- **Field Type**: Number field
- **Default**: 2 seconds
- **Description**: Simulate typing delay

#### Online Status
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Show online status

## Variables Usage

### Input Variables
- `{{recipient_number}}`: Dynamic recipient
- `{{message_content}}`: Dynamic message text
- `{{contact_name}}`: Contact reference

### Output Variables
- `{{message_sent}}`: Success status
- `{{send_time}}`: Timestamp of sending

## Common Use Cases

### 1. Personal Reminders
Send automated reminders to contacts

### 2. Group Broadcasts
Send messages to multiple personal contacts

### 3. Follow-ups
Automated follow-up messages

### 4. Status Updates
Share updates with specific contacts

## Technical Notes
- Uses WhatsApp Web automation
- Simulates human typing patterns
- Handles emoji and formatting
- Manages online presence
- Supports delivery confirmation

---

**Last Updated:** September 07, 2024 at 02:51:15 PM
