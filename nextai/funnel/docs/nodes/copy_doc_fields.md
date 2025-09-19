<!-- Last Updated: 2024-11-27 15:54:08.888773 -->
# Copy Document Fields

## Overview
The Copy Document Fields node copies field values between documents. It enables field mapping, document duplication, and data synchronization between related documents with support for field transformation during the copy process.

## Category and Type
- **Category**: Document
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Duplicate documents with modifications
- Copy fields between related documents
- Synchronize data across doctypes
- Create document templates
- Archive document versions
- Transfer field values
- Clone records
- Migrate data between documents

## Configuration Fields

### Source Document

#### Source Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to copy from
- **Source**: All available doctypes

#### Source Document Name
- **Field Type**: Text field (required)
- **Description**: Specific document to copy from
- **Supports**: Variables like {{source_doc}}

### Target Document

#### Target Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to copy to

#### Target Document Name
- **Field Type**: Text field
- **Description**: Existing document or new name
- **Leave empty**: To create new document

### Field Mapping

#### Fields to Copy
- **Field Type**: Multi-select or mapping table
- **Options**:
  - All fields
  - Selected fields
  - Custom mapping
- **Default**: All compatible fields

#### Field Map
- **Field Type**: Key-value pairs
- **Format**: source_field: target_field
- **Description**: Custom field mapping

#### Exclude Fields
- **Field Type**: Multi-select
- **Description**: Fields to skip during copy
- **Default**: System fields (modified, created, etc.)

### Copy Options

#### Include Child Tables
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Copy child table records

#### Override Existing
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Overwrite existing field values

#### Transform Values
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Apply transformations during copy

## Variables Usage

### Input Variables
- `{{source_document}}`: Source document name
- `{{target_document}}`: Target document name
- `{{field_mapping}}`: Dynamic field mapping

### Output Variables
- `{{copied_document}}`: Target document name
- `{{copied_fields}}`: List of copied fields
- `{{copy_status}}`: Success or failure

## Common Use Cases

### 1. Duplicate Order
```
Source: Sales Order - SO-001
Target: New Sales Order
Exclude: workflow_state, docstatus
Modify: delivery_date, customer_po
```

### 2. Quote to Order
```
Source Doctype: Quotation
Target Doctype: Sales Order
Field Map: Custom mapping
Transform: Status fields
```

### 3. Template Creation
```
Source: Existing document
Target: Template document
Exclude: Transaction-specific fields
Include: Configuration fields
```

### 4. Archive Document
```
Source: Active document
Target: Archive doctype
Add: archived_date, archived_by
Preserve: All original fields
```

### 5. Cross-Module Copy
```
Source: CRM Lead
Target: Customer
Field Map:
  lead_name: customer_name
  email_id: email_id
```

## Best Practices

1. **Field Compatibility**: Ensure field types match
2. **Validation**: Validate after copying
3. **Permissions**: Check user permissions
4. **Child Tables**: Handle child records properly
5. **Unique Fields**: Handle unique constraints
6. **Audit Trail**: Log copy operations
7. **Testing**: Test with various document types

## Related Nodes
- **Create Doctype**: For new documents
- **Update Doctype**: For updates
- **Data to Doc**: For complex operations
- **Variable Filter**: For field transformation

## Technical Notes
- Validates field compatibility
- Handles field type conversions
- Preserves field permissions
- Manages linked fields
- Supports custom fields
- Handles attachments
- Maintains referential integrity
- Logs all copy operations

---

**Last Updated:** November 27, 2024 at 03:54:08 PM
