<!-- Last Updated: 2024-08-30 20:32:51.097415 -->
# Create Document

## Overview
The Create Document node creates new Frappe documents with specified field values. It provides a straightforward way to create records in the database with validation, permission checking, and automatic field population.

## Category and Type
- **Category**: Document
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Create new records from workflow data
- Generate documents programmatically
- Save form submissions
- Create child documents
- Generate transactional records
- Create user accounts
- Log workflow events
- Initialize new entities

## Configuration Fields

### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to create
- **Source**: All available doctypes

### Field Values
- **Field Type**: Key-value pairs (required)
- **Description**: Field names and their values
- **Format**: field_name: value
- **Supports**: Variables in values

### Document Options

#### Name/ID
- **Field Type**: Text field (optional)
- **Description**: Explicit document name
- **Default**: Auto-generated based on naming series

#### Submit After Creation
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Auto-submit if document is submittable

#### Ignore Mandatory
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Skip mandatory field validation

#### Ignore Permissions
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Bypass permission checks

## Variables Usage

### Input Variables
- Any workflow variable can be used in field values
- `{{variable_name}}`: Direct variable reference
- Supports nested objects for child tables

### Output Variables
- `{{created_doc_name}}`: Name of created document
- `{{created_doc}}`: Complete document object
- `{{creation_status}}`: Success or error status

## Common Use Cases

### 1. Create Customer
```
Doctype: Customer
Fields:
  customer_name: {{company_name}}
  customer_type: "Company"
  territory: {{region}}
  customer_group: "Commercial"
```

### 2. Create Task
```
Doctype: Task
Fields:
  subject: {{task_title}}
  description: {{task_description}}
  assigned_to: {{assignee}}
  due_date: {{deadline}}
```

### 3. Create Sales Order
```
Doctype: Sales Order
Fields:
  customer: {{customer_id}}
  delivery_date: {{requested_date}}
  items: {{order_items_array}}
Submit After Creation: true
```

### 4. Create User
```
Doctype: User
Fields:
  email: {{user_email}}
  first_name: {{first_name}}
  last_name: {{last_name}}
  roles: [{"role": "Customer"}]
```

### 5. Create Log Entry
```
Doctype: Activity Log
Fields:
  activity_type: "Workflow Execution"
  user: {{current_user}}
  timestamp: {{current_datetime}}
  details: {{workflow_details}}
```

## Best Practices

1. **Field Validation**: Ensure all required fields are provided
2. **Data Types**: Match variable types to field types
3. **Naming**: Use naming series or provide unique names
4. **Permissions**: Respect user permissions
5. **Child Tables**: Structure nested data correctly
6. **Error Handling**: Handle creation failures gracefully
7. **Duplicates**: Check for existing records if needed
8. **Testing**: Test with various data scenarios

## Related Nodes
- **Update Doctype**: For modifying existing documents
- **Data to Doc**: For more complex document operations
- **Copy Doc Fields**: For duplicating documents
- **Variable Filter**: For preparing document data

## Technical Notes
- Validates against doctype schema
- Triggers document hooks and events
- Respects field permissions
- Handles auto-name generation
- Supports custom fields
- Creates audit trail entries
- Manages linked documents
- Supports bulk creation with loops

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
