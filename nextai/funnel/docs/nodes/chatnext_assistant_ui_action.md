<!-- Last Updated: 2024-08-30 20:32:51.213165 -->
# ChatNext Assistant UI Action

## Overview
The ChatNext Assistant UI Action node provides interactive UI actions within the ChatNext Assistant interface. It allows users to create documents, update existing documents, or redirect to different routes through the assistant conversation. This node enables dynamic document management and navigation without leaving the chat interface.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Create new documents from within the chat interface
- Update existing documents based on user input
- Redirect users to specific pages or forms
- Provide document creation as a chat action
- Enable in-chat document editing
- Navigate users to relevant resources
- Complete workflows with document creation
- Update records based on conversation context

## Configuration Fields

### Action Type
- **Field Type**: Select dropdown (required)
- **Default**: "create_document"
- **Options**:
  - **Create Document**: Creates a new document with prefilled data
  - **Update Document**: Updates an existing document
  - **Redirect To**: Redirects to a specific route/URL

### For Create Document Action

#### Doctype
- **Field Type**: Select dropdown (required)
- **Visible When**: Action Type = "Create Document"
- **Data Source**: Dynamic list from `/api/resource/DocType`
- **Description**: Select the document type to create
- **Search Enabled**: Yes

#### Prefill Json
- **Field Type**: Textarea (required)
- **Visible When**: Action Type = "Create Document"
- **Rows**: 3
- **Format**: JSON
- **Description**: JSON data to prefill in the new document
- **Supports Variables**: Yes

### For Update Document Action

#### Document Json
- **Field Type**: Textarea (required)
- **Visible When**: Action Type = "Update Document"
- **Rows**: 3
- **Format**: JSON
- **Description**: JSON containing document name and fields to update
- **Supports Variables**: Yes

### For Redirect Action

#### Route
- **Field Type**: Text field (required)
- **Visible When**: Action Type = "Redirect To"
- **Format**: Plain text
- **Description**: Route or URL to redirect to
- **Supports Variables**: Yes

## Variables Usage

### Input Variables
- `{{user_data}}`: User information for document creation
- `{{form_responses}}`: Form data collected from chat
- `{{document_id}}`: ID of document to update
- `{{calculated_values}}`: Computed values for fields
- `{{context_data}}`: Contextual information from conversation

### Example Variable Usage

#### Create Document
```json
{
  "customer_name": "{{user_name}}",
  "email": "{{user_email}}",
  "request_type": "{{selected_service}}",
  "priority": "{{priority_level}}",
  "description": "{{issue_description}}"
}
```

#### Update Document
```json
{
  "name": "{{document_name}}",
  "status": "{{new_status}}",
  "assigned_to": "{{assignee}}",
  "comments": "{{update_comments}}"
}
```

#### Redirect
```
/app/{{doctype}}/{{document_name}}
```

## Common Use Cases

### 1. Create Support Ticket
```
Action Type: Create Document
Doctype: Issue
Prefill Json: {
  "subject": "{{issue_subject}}",
  "description": "{{issue_details}}",
  "customer": "{{customer_id}}",
  "priority": "High"
}
```

### 2. Update Order Status
```
Action Type: Update Document
Document Json: {
  "name": "{{order_id}}",
  "status": "Processing",
  "expected_delivery": "{{delivery_date}}",
  "notes": "Order confirmed via chat"
}
```

### 3. Navigate to Dashboard
```
Action Type: Redirect To
Route: /app/dashboard/{{user_role}}-dashboard
```

### 4. Create Lead from Chat
```
Action Type: Create Document
Doctype: Lead
Prefill Json: {
  "lead_name": "{{contact_name}}",
  "email_id": "{{email}}",
  "mobile_no": "{{phone}}",
  "source": "ChatNext Assistant",
  "interest": "{{product_interest}}"
}
```

### 5. Update Customer Profile
```
Action Type: Update Document
Document Json: {
  "name": "{{customer_id}}",
  "preferred_contact": "{{contact_preference}}",
  "communication_language": "{{language}}",
  "last_interaction": "{{current_datetime}}"
}
```

## Best Practices

### Document Creation
1. **Validation**: Ensure all required fields are included in prefill JSON
2. **Permissions**: Verify user has permission to create the doctype
3. **Default Values**: Include sensible defaults for optional fields
4. **Error Handling**: Handle creation failures gracefully
5. **Confirmation**: Show confirmation after successful creation

### Document Updates
1. **Document Existence**: Verify document exists before updating
2. **Field Validation**: Ensure update fields are valid for the doctype
3. **Partial Updates**: Only update necessary fields
4. **Audit Trail**: Updates are logged in document history
5. **Conflict Resolution**: Handle concurrent update scenarios

### Navigation
1. **Valid Routes**: Ensure redirect routes are valid and accessible
2. **Dynamic Routes**: Use variables for flexible navigation
3. **Permission Check**: Verify user can access the target route
4. **Context Preservation**: Pass relevant context in route parameters
5. **Back Navigation**: Consider how users return to chat

### Variable Usage
1. **JSON Validation**: Validate JSON structure before submission
2. **Variable Availability**: Ensure all variables exist before use
3. **Escaping**: Properly escape special characters in JSON
4. **Type Matching**: Ensure variable types match field types
5. **Null Handling**: Handle empty or null variable values

## Related Nodes
- **Assistant Form Question**: For collecting document data
- **Assistant Message**: For confirming actions
- **Assistant Multi Actions**: For offering multiple UI actions
- **Data to Doc**: For alternative document creation
- **Update Doc**: For backend document updates
- **Variable Filter**: For preparing document data
- **Assistant Text Question**: For collecting individual fields
- **Trigger Funnel**: For complex document workflows
- **Call API**: For custom document operations

## Technical Notes
- Integrates with Frappe's document model
- Respects field-level permissions
- Validates against doctype field definitions
- Supports custom fields and doctypes
- Creates documents in draft state by default
- Update operations are atomic
- Redirect works with both internal and external URLs
- Actions are performed in user context
- Supports document workflow states
- Maintains document version history

## Error Handling
- Invalid JSON format triggers error message
- Missing required fields prevents submission
- Permission errors are clearly displayed
- Network failures are handled gracefully
- Document lock conflicts are managed
- Invalid routes show error page
- Validation errors display field-specific messages

## Security Considerations
1. **Permission Checks**: All operations respect user permissions
2. **Input Sanitization**: JSON input is sanitized
3. **XSS Prevention**: Route inputs are validated
4. **CSRF Protection**: Actions use CSRF tokens
5. **Audit Logging**: All actions are logged for audit

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
