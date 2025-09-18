<!-- Last Updated: 2024-08-30 20:32:51.378309 -->
# Data to Document

## Overview
The Data to Doc node creates or updates Frappe documents from workflow data. It maps workflow variables to document fields with automatic validation, permission checking, and error handling. This node is essential for persisting workflow data into the database.

## Category and Type
- **Category**: Document
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Create new documents from workflow data
- Update existing documents with workflow results
- Save form submissions to database
- Log workflow activities
- Create child documents
- Batch create multiple documents
- Transform and save data
- Archive workflow outputs

## Configuration Fields

### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Target document type
- **Source**: All available doctypes in system

### Operation Mode
- **Field Type**: Select dropdown (required)
- **Options**:
  - Insert (create new)
  - Update (modify existing)
  - Insert or Update (upsert)

### Document Name
- **Field Type**: Text field
- **Required for**: Update operations
- **Description**: Name of document to update

### Field Mapping
- **Field Type**: Key-value pairs
- **Description**: Map workflow variables to document fields
- **Format**: field_name: {{variable_name}}

### Submit Document
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Auto-submit document after creation

### Ignore Permissions
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Bypass permission checks (admin only)

## Variables Usage

### Input Variables
- Any workflow variable can be mapped to document fields
- Supports nested objects for child tables
- Arrays for multi-value fields

### Output Variables
- `document_name`: Name of created/updated document
- `document_status`: Operation status
- `document_data`: Full document data after save

## Common Use Cases

### 1. Create Customer from Form
```json
{
  "doctype": "Customer",
  "customer_name": "{{form_name}}",
  "email_id": "{{form_email}}",
  "mobile_no": "{{form_phone}}",
  "customer_type": "Individual"
}
```

### 2. Log Workflow Activity
```json
{
  "doctype": "Workflow Log",
  "workflow_name": "{{workflow_id}}",
  "status": "{{current_status}}",
  "timestamp": "{{current_datetime}}",
  "user": "{{user_email}}"
}
```

### 3. Create Order with Items
```json
{
  "doctype": "Sales Order",
  "customer": "{{customer_name}}",
  "items": [
    {
      "item_code": "{{item_1}}",
      "qty": "{{qty_1}}"
    }
  ]
}
```

### 4. Update Task Status
```json
{
  "doctype": "Task",
  "name": "{{task_id}}",
  "status": "Completed",
  "completion_date": "{{today}}",
  "completed_by": "{{assigned_user}}"
}
```

## Best Practices

1. **Field Validation**: Ensure all required fields are mapped
2. **Data Types**: Match variable types to field types
3. **Error Handling**: Handle document validation errors
4. **Permissions**: Consider user permissions
5. **Naming**: Use naming series or explicit names
6. **Child Tables**: Structure nested data properly
7. **Workflows**: Respect document workflows
8. **Bulk Operations**: Use batch mode for multiple documents

## Related Nodes
- **Update Doctype**: For simple updates
- **Create Doctype**: For simple creation
- **Copy Doc Fields**: For document duplication
- **Variable Filter**: For data preparation
- **Execute Python**: For complex document operations

## Technical Notes
- Validates against doctype field definitions
- Respects field permissions and hidden fields
- Triggers document hooks and events
- Maintains audit trail
- Supports custom fields
- Handles file attachments
- Manages linked documents
- Supports document versioning

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
