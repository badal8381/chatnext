<!-- Last Updated: 2024-08-30 20:32:52.409400 -->
# On Funnel Trigger

## Overview
The On Funnel Trigger node triggers when another funnel workflow starts this funnel. It enables funnel chaining, workflow composition, and creation of reusable workflow components that can be called from other workflows.

## Category and Type
- **Category**: Trigger
- **Type**: Trigger
- **Element Type**: Trigger

## When to Use It
Use this node when you need to:
- Create reusable workflow components
- Chain multiple workflows together
- Build modular workflow architecture
- Implement sub-workflows
- Create workflow libraries
- Handle complex multi-step processes
- Share workflows between teams
- Implement workflow inheritance

## Configuration Fields

### Trigger Name
- **Field Type**: Text field (required)
- **Description**: Unique identifier for this trigger
- **Used By**: Other funnels reference this name

### Accept Parameters
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Accept variables from calling funnel

### Required Parameters
- **Field Type**: List field
- **Description**: List of required parameter names
- **Validation**: Ensures parameters are provided

### Parameter Validation
- **Field Type**: JSON field
- **Description**: Validation rules for parameters
- **Format**: JSON schema for validation

### Access Control
- **Field Type**: Select dropdown
- **Options**:
  - Public (any funnel can trigger)
  - Private (only same workspace)
  - Restricted (specific funnels only)

### Allowed Funnels
- **Field Type**: Multi-select
- **Visible When**: Access Control = Restricted
- **Description**: Funnels allowed to trigger this

## Variables Usage

### Input Variables
Variables passed from the calling funnel:
- `{{caller_funnel}}`: Name of calling funnel
- `{{caller_task}}`: Task ID of caller
- All passed parameters as variables

### Output Variables
Can return variables to calling funnel:
- Define return variables in configuration
- Values passed back on completion

## Common Use Cases

### 1. Email Template Workflow
```
Trigger Name: send_email_template
Required Parameters: recipient, subject, template_id
Use: Reusable email sending component
```

### 2. Data Validation Sub-workflow
```
Trigger Name: validate_customer_data
Required Parameters: customer_data
Return Variables: validation_result, error_messages
```

### 3. Approval Process Component
```
Trigger Name: approval_workflow
Required Parameters: document_type, document_id, approver
Access Control: Private
```

### 4. Notification Handler
```
Trigger Name: send_notifications
Accept Parameters: true
Parameter Validation: { "channels": ["email", "sms", "push"] }
```

### 5. Error Handler Workflow
```
Trigger Name: error_handler
Required Parameters: error_type, error_message, context
Access Control: Public
```

## Best Practices

1. **Naming Convention**: Use descriptive trigger names
2. **Parameter Documentation**: Document expected parameters
3. **Validation**: Validate all input parameters
4. **Error Handling**: Handle missing parameters gracefully
5. **Access Control**: Set appropriate access levels
6. **Version Control**: Version your reusable workflows
7. **Testing**: Test with various parameter combinations
8. **Return Values**: Define clear return contracts

## Related Nodes
- **Trigger Funnel**: To call other funnels
- **Manual Trigger**: For manual workflow start
- **Stop Current Workflow**: To return control
- **Variable Filter**: To process parameters
- **Wait for Nodes to Complete**: For synchronization

## Technical Notes
- Creates workflow dependency chain
- Maintains separate execution context
- Supports nested funnel calls
- Handles circular dependency detection
- Preserves caller context
- Supports async and sync execution
- Implements parameter passing by value
- Logs all inter-funnel communications

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
