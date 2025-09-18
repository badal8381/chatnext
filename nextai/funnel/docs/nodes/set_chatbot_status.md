<!-- Last Updated: 2024-08-30 20:32:52.339940 -->
# Set Chatbot Status

## Overview
The Set Chatbot Status node updates the status of a ChatNext chatbot conversation. It controls chatbot availability, conversation state, and session management, enabling dynamic control over chatbot interactions within workflows.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Enable/disable chatbot for users
- Change conversation status
- End chatbot sessions
- Transfer to human agent
- Set chatbot availability
- Pause conversations
- Mark conversations complete
- Control chatbot behavior

## Configuration Fields

### Status Configuration

#### Conversation Status
- **Field Type**: Select dropdown (required)
- **Options**:
  - Active
  - Paused
  - Completed
  - Transferred
  - Disabled
- **Description**: New status for conversation

#### Session ID
- **Field Type**: Text field
- **Description**: Specific session to update
- **Supports**: Variables like {{session_id}}

#### Apply To
- **Field Type**: Select dropdown
- **Options**:
  - Current session
  - All user sessions
  - Specific session
- **Default**: Current session

### Status Options

#### Status Message
- **Field Type**: Textarea
- **Description**: Message to display on status change
- **Example**: "Conversation paused. Agent will resume shortly."

#### Transfer To
- **Field Type**: User selector
- **Visible When**: Status = "Transferred"
- **Description**: User/agent to transfer to

#### Disable Duration
- **Field Type**: Number field
- **Visible When**: Status = "Disabled"
- **Description**: Minutes to disable chatbot
- **Default**: Permanent

## Variables Usage

### Input Variables
- `{{session_id}}`: Session to update
- `{{new_status}}`: Dynamic status value
- `{{transfer_user}}`: Transfer target

### Output Variables
- `{{previous_status}}`: Status before change
- `{{status_changed}}`: Boolean success indicator
- `{{affected_sessions}}`: Number of sessions updated

## Common Use Cases

### 1. Transfer to Human
```
Status: Transferred
Transfer To: {{available_agent}}
Message: "Connecting you to an agent..."
```

### 2. Complete Conversation
```
Status: Completed
Message: "Thank you for using our service"
Log conversation for analytics
```

### 3. Temporary Disable
```
Status: Disabled
Duration: 30 minutes
Message: "Chat will resume at {{resume_time}}"
```

### 4. Pause for Processing
```
Status: Paused
Process backend operations
Resume when complete
```

### 5. End All Sessions
```
Apply To: All user sessions
Status: Completed
Used for logout or cleanup
```

## Best Practices

1. **Clear Communication**: Inform users of status changes
2. **Graceful Transitions**: Handle status changes smoothly
3. **Session Management**: Track session states properly
4. **Error Handling**: Handle invalid sessions
5. **Logging**: Log all status changes
6. **User Experience**: Minimize disruption
7. **Testing**: Test various status transitions

## Related Nodes
- **ChatNext Assistant Trigger**: To start conversations
- **ChatNext Assistant Message**: For status messages
- **Stop Current Workflow**: To end workflows
- **Variable Filter**: For status logic

## Technical Notes
- Updates session state in real-time
- Maintains conversation history
- Handles concurrent sessions
- Triggers status change events
- Preserves conversation context
- Supports bulk status updates
- Implements state machine logic
- Integrates with agent systems

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
