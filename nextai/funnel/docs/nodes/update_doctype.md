<!-- Last Updated: 2024-08-30 20:32:51.075889 -->
# Update Document

## Overview
The Update Document node updates existing Frappe documents with new field values. It provides a simple interface for modifying document fields, supporting both single and batch updates with validation and permission checking.

## Category and Type
- **Category**: Document
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Update document status
- Modify field values
- Change document assignments
- Update timestamps
- Set calculated values
- Bulk update records
- Sync data changes
- Update document relationships

## Configuration Fields

### Document Selection

#### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to update
- **Source**: All available doctypes

#### Document Name
- **Field Type**: Text field (required)
- **Description**: Document to update
- **Supports**: Variables like {{doc_name}}

### Update Fields

#### Fields to Update
- **Field Type**: Key-value pairs (required)
- **Description**: Field name and new value pairs
- **Format**: field_name: new_value
- **Supports**: Variables in values

#### Update Mode
- **Field Type**: Select dropdown
- **Options**:
  - Replace (overwrite values)
  - Append (for list fields)
  - Increment (for numeric fields)
- **Default**: Replace

### Options

#### Save Document
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Save after updating fields

#### Validate
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Run validation before saving

#### Ignore Permissions
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Bypass permission checks

## Variables Usage

### Input Variables
- `{{document_name}}`: Document to update
- `{{field_values}}`: Dynamic field values
- Any workflow variable for field values

### Output Variables
- `{{update_status}}`: Success or failure status
- `{{updated_doc}}`: Updated document data
- `{{modified_fields}}`: List of modified fields

## Common Use Cases

### 1. Status Update
```
Doctype: Sales Order
Document Name: {{order_id}}
Fields:
  status: "Delivered"
  delivery_date: {{today}}
```

### 2. Assign User
```
Doctype: Task
Document Name: {{task_id}}
Fields:
  assigned_to: {{selected_user}}
  status: "Assigned"
```

### 3. Update Calculation
```
Doctype: Invoice
Document Name: {{invoice_name}}
Fields:
  total_amount: {{calculated_total}}
  tax_amount: {{tax_value}}
```

### 4. Bulk Status Change
```
Loop through document list:
  Doctype: Lead
  Document Name: {{current_lead}}
  Fields:
    status: "Contacted"
    last_contact: {{current_datetime}}
```

### 5. Increment Counter
```
Doctype: Item
Document Name: {{item_code}}
Update Mode: Increment
Fields:
  view_count: 1
```

## Best Practices

1. **Validation**: Always validate before updating
2. **Permissions**: Respect user permissions
3. **Field Types**: Match value types to field types
4. **Error Handling**: Handle update failures
5. **Audit Trail**: Updates are logged automatically
6. **Batch Updates**: Use transactions for multiple updates
7. **Performance**: Update only necessary fields
8. **Testing**: Test with different scenarios

## Related Nodes
- **Data to Doc**: For creating new documents
- **Create Doctype**: For simple document creation
- **Copy Doc Fields**: For copying between documents
- **Variable Filter**: For preparing update data
- **Execute Python**: For complex updates

## Technical Notes
- Respects field-level permissions
- Triggers document hooks
- Maintains document history
- Validates against field definitions
- Supports custom fields
- Handles linked documents
- Updates modified timestamp
- Preserves document workflow state

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
