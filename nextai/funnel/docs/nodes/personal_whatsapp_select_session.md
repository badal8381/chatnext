<!-- Last Updated: 2024-09-07 14:51:14.971835 -->
# Personal WhatsApp Select Session

## Overview
The Personal WhatsApp Select Session node selects an active WhatsApp Web session for subsequent personal WhatsApp operations. It manages multiple WhatsApp connections and ensures the correct session is used.

## Category and Type
- **Category**: Personal WhatsApp
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Session Selection
- **Field Type**: Select dropdown (required)
- **Description**: Available WhatsApp Web sessions
- **Options**: List of connected sessions

### Session Options
- **Create New**: Checkbox - Create new session if needed
- **Verify Status**: Checkbox - Check session is active
- **Reconnect**: Checkbox - Attempt reconnection if disconnected

## Variables Usage
### Output Variables
- `{{selected_session}}`: Active session ID
- `{{session_status}}`: Connection status
- `{{phone_number}}`: Associated phone number

## Common Use Cases
- Switch between multiple WhatsApp accounts
- Verify session before sending messages
- Manage personal and business accounts
- Handle session failures

## Technical Notes
- Manages WhatsApp Web connections
- Handles QR code authentication
- Maintains session persistence
- Supports multiple concurrent sessions

---

**Last Updated:** September 07, 2024 at 02:51:14 PM
