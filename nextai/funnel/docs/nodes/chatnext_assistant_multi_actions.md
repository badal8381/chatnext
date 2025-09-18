<!-- Last Updated: 2025-09-14 11:58:01.382261 -->
# Document Actions (ChatNext Assistant Multi Actions)

## Overview
The Document Actions node (also known as ChatNext Assistant Multi Actions) presents users with multiple actionable buttons in the ChatNext Assistant interface. This node allows users to choose from different actions that can be performed on documents, with optional form-based data collection for each action. It creates dynamic workflows where user selections determine the next steps in the process.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Present multiple action choices to users
- Create branching workflows based on user selection
- Collect additional information for specific actions
- Provide document-specific operations
- Implement approval/rejection workflows
- Create dynamic action menus
- Allow users to choose from different processing options
- Implement multi-step decision processes

## Configuration Fields

### Document Context
- **Select Doctype**: Dropdown (required)
  - Selects the document type to work with
  - Fetches from `/api/method/nextai.funnel.apis.fetch_data.get_searched_doc_list`
  - Searchable with 1000 item limit
  - Filters: `doctype=DocType&limit=20.523`

### Document Reference
- **Doc Name**: Text field (required)
  - Variable name or direct reference to the document
  - Supports variable interpolation like `{{doc_name}}`
  - Plain text input format

### User Assignment
- **User ID or User Role**: Text field (required)
  - Specify target user or role for the actions
  - Can be user ID or role name
  - Supports variable values like `{{current_user}}`

- **Do not assign to users**: Checkbox
  - Default: false
  - When enabled: Actions won't be assigned to specific users
  - Useful for system-wide or anonymous actions

### Action Configuration
- **Actions**: Data grid (at least 1 action required)
  - **Action**: Text field (required, 1-100 characters)
    - The button label displayed to users
    - Examples: "Approve", "Reject", "Review", "Process"

### Assistant Integration
- **Open ChatNext Assistant**: Checkbox
  - Default: false
  - When enabled: Actions open in ChatNext Assistant interface
  - Required for form-based data collection

### Form Questions (conditional, appears when "Open ChatNext Assistant" is enabled)
For each action, you can configure form-based data collection:

- **Info required for this action**: Checkbox
  - When enabled: Shows form configuration options
  - Allows collecting additional data before action execution

### Dynamic Form Configuration (when form questions are enabled)
- **Dynamic Form**: Checkbox
  - When enabled: Create forms using JSON
  - When disabled: Select from pre-built forms

**When Dynamic Form is disabled:**
- **Select Form**: Dropdown (required)
  - Choose from existing Microapp Form Widgets
  - Fetches from `/api/resource/Microapp Form Widget`

**When Dynamic Form is enabled:**
- **FormIO Json**: Textarea (required)
  - JSON configuration for the form structure
  - HTML format input
  - Define complete form schema

### Form Data Management
- **Pre-fill data (JSON)**: Textarea
  - JSON data to pre-populate form fields
  - Supports variable interpolation

- **Answer Variable**: Text field (required when form is enabled)
  - Variable name to store form responses
  - Description: "Name of variable where the answer (JSON) from user to be stored into"

- **Enable Data Update on Submit**: Checkbox
  - Allows updating existing data on form submission
  - Default: false

### Internal Configuration (hidden fields)
- **Output Handles Array Field**: Hidden field
  - Default: "buttons"
  - System field for managing output connections

- **Output Handle Key Field**: Hidden field
  - Default: "option"
  - System field for routing user selections

## Variables Usage

### Created Variables
This node automatically creates:
- `selected_option` (string): The action button chosen by the user
- `options_data` (object): Contains data from action execution
  - Keys: Dynamic based on `$data.answer_key`

### Input Variables
- `{{doctype}}`: Document type to operate on
- `{{doc_name}}`: Specific document identifier
- `{{user_id}}`: Target user for actions
- `{{form_data}}`: Pre-fill data for forms
- `{{current_user}}`: Current user context

### Example Variable Usage
```json
{
  "doctype": "{{document_type}}",
  "doc_variable": "{{current_document}}",
  "user_data": "{{assigned_user}}",
  "prefill_data": {
    "reviewer": "{{current_user}}",
    "review_date": "{{today}}"
  }
}
```

## Common Use Cases

### 1. Document Approval Workflow
```json
{
  "actions": [
    {"option": "Approve"},
    {"option": "Reject"},
    {"option": "Request Changes"}
  ]
}
```

### 2. Order Processing Actions
```json
{
  "actions": [
    {"option": "Process Order"},
    {"option": "Hold for Review"},
    {"option": "Cancel Order"},
    {"option": "Request Information"}
  ]
}
```

### 3. Support Ticket Actions
```json
{
  "actions": [
    {"option": "Resolve Ticket"},
    {"option": "Escalate to Manager"},
    {"option": "Request More Info"},
    {"option": "Transfer to Department"}
  ]
}
```

### 4. Content Review Process
```json
{
  "actions": [
    {"option": "Publish"},
    {"option": "Schedule for Later"},
    {"option": "Return for Edits"},
    {"option": "Archive"}
  ]
}
```

### 5. Quality Control Actions
```json
{
  "actions": [
    {"option": "Pass Quality Check"},
    {"option": "Fail - Minor Issues"},
    {"option": "Fail - Major Issues"},
    {"option": "Needs Re-inspection"}
  ]
}
```

## Best Practices

### Action Design
1. **Clear Action Labels**: Use descriptive, action-oriented button text
2. **Logical Grouping**: Group related actions together
3. **Limit Options**: Don't overwhelm users with too many choices
4. **Consistent Naming**: Use consistent terminology across workflows

### Form Integration
1. **Conditional Forms**: Only request forms for actions that truly need additional input
2. **Smart Pre-filling**: Use variables to reduce user input requirements
3. **Validation**: Implement proper form validation for required fields
4. **User Experience**: Keep forms concise and relevant to the action

### Variable Management
1. **Descriptive Variables**: Use clear variable names for answers
2. **Data Structure**: Plan the structure of collected data carefully
3. **Error Handling**: Consider what happens if variables are missing
4. **State Management**: Track action states across workflow steps

### Workflow Design
1. **Clear Outcomes**: Each action should have a well-defined outcome
2. **Branching Logic**: Plan different paths for different actions
3. **User Feedback**: Provide confirmation messages for completed actions
4. **Rollback Capability**: Consider implementing undo functionality where appropriate

### Security Considerations
1. **Permission Checks**: Ensure users have appropriate permissions for actions
2. **Data Validation**: Validate all form inputs thoroughly
3. **Audit Trail**: Log all actions taken for compliance
4. **Role-based Access**: Use user roles to control available actions

## Related Nodes
- **Assistant Form Question**: For complex form-based data collection
- **Assistant Message**: For providing context before presenting actions
- **Data to Doc**: For saving action results to documents
- **Trigger Funnel**: For starting different processes based on selected actions
- **Variable Filter**: For processing action data
- **Document Event Trigger**: For responding to document state changes
- **Update Doctype**: For modifying documents based on actions
- **Send Notification**: For notifying users of action completion
- **Assistant Text Question**: For simple text collection with actions

## Technical Notes
- Actions create multiple output handles for workflow branching
- Each action can have its own output path in the flow
- Form responses are stored as JSON in specified variables
- Supports both synchronous and asynchronous action processing
- Integrates with Frappe's permission system
- Can handle both document-specific and general actions
- Output handles are dynamically generated based on action configuration
- Supports custom styling and theming for buttons

---

**Last Updated:** September 14, 2025 at 11:58:01 AM
