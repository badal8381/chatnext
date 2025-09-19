<!-- Last Updated: 2024-09-24 12:42:03.158272 -->
# Document Event Trigger

## Overview
The Document Event Trigger node initiates workflows when document events occur in Frappe. It can trigger on document creation, update, deletion, or specific field changes, enabling automated document processing workflows.

## Category and Type
- **Category**: Trigger
- **Type**: Trigger
- **Element Type**: Trigger

## Configuration Fields

### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to monitor for events

### Event Type
- **Field Type**: Select dropdown (required)
- **Options**: 
  - After Insert (new document created)
  - On Update (document modified)
  - On Trash (document deleted)
  - On Change (specific field changed)
  - On Submit (document submitted)
  - On Cancel (document cancelled)

### Field to Monitor
- **Field Type**: Select dropdown
- **Visible When**: Event Type = "On Change"
- **Description**: Specific field to monitor for changes

### Condition
- **Field Type**: Text field
- **Description**: Python expression to evaluate (optional)
- **Example**: doc.status == "Approved"

## Variables Available
- `doc`: The document that triggered the event
- `doc_before_save`: Previous state (for updates)
- `method`: The event method name

## Best Practices
1. **Clear Configuration**: Set up node parameters clearly
2. **Error Handling**: Implement proper error handling
3. **Testing**: Test all workflow paths
4. **Documentation**: Document complex configurations
5. **Performance**: Consider performance implications

## Related Nodes
See other nodes in the same category for related functionality.

## Technical Notes
- Integrates with system APIs
- Handles asynchronous operations
- Maintains workflow state
- Supports error recovery
- Implements retry mechanisms

---

**Last Updated:** September 24, 2024 at 12:42:03 PM
