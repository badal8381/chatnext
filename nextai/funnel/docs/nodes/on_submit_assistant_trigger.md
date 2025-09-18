<!-- Last Updated: 2024-08-30 20:32:50.693820 -->
# On Submit Assistant Trigger

## Overview
The On Submit Assistant Trigger node initiates ChatNext Assistant workflows when documents are submitted in Frappe. It provides context-aware assistance at the point of document submission, enabling automated post-submission processes and validations.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Trigger
- **Element Type**: Trigger

## When to Use It
Use this node when you need to:
- Trigger assistant on document submission
- Provide post-submission guidance
- Validate submitted documents
- Start approval workflows
- Send submission notifications
- Create follow-up tasks
- Generate submission reports
- Initiate document processing

## Configuration Fields

### Trigger Configuration

#### Doctype
- **Field Type**: Select dropdown (required)
- **Description**: Document type to monitor
- **Source**: Submittable doctypes only

#### Trigger Name
- **Field Type**: Text field (required)
- **Description**: Unique identifier for trigger

#### Show Assistant
- **Field Type**: Select dropdown
- **Options**:
  - Modal dialog
  - Side panel
  - Notification
- **Default**: Modal dialog

### Conditions

#### Conditional Trigger
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Add conditions for triggering

#### Trigger Condition
- **Field Type**: Text field
- **Visible When**: Conditional Trigger = true
- **Description**: Python expression to evaluate
- **Example**: doc.total_amount > 10000

### Assistant Options

#### Assistant Title
- **Field Type**: Text field
- **Default**: "Document Submitted"
- **Description**: Title shown in assistant

#### Initial Message
- **Field Type**: Textarea
- **Description**: First message to display
- **Supports**: Variables from document

#### Auto-start
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Start conversation automatically

## Variables Usage

### Input Variables
Available in assistant context:
- `{{doc}}`: Submitted document data
- `{{doctype}}`: Document type
- `{{doc_name}}`: Document name
- `{{user}}`: User who submitted
- `{{submission_time}}`: Timestamp

### Output Variables
- `{{assistant_session}}`: Session ID
- `{{user_responses}}`: Collected responses

## Common Use Cases

### 1. Order Submission
```
Doctype: Sales Order
Message: "Order {{name}} submitted successfully"
Actions: Send confirmation, Create delivery task
```

### 2. Expense Approval
```
Doctype: Expense Claim
Condition: doc.total_amount > 5000
Message: "High-value claim requires additional approval"
Route to approval workflow
```

### 3. Invoice Processing
```
Doctype: Sales Invoice
Message: "Invoice submitted. Send to customer?"
Options: Email now, Schedule, Skip
```

### 4. Quality Check
```
Doctype: Quality Inspection
Message: "Inspection complete. Next steps:"
Provide remediation guidance if failed
```

### 5. Contract Activation
```
Doctype: Contract
Message: "Contract activated. Set up recurring tasks?"
Create scheduled activities
```

## Best Practices

1. **User Context**: Provide relevant context
2. **Clear Actions**: Offer clear next steps
3. **Conditional Logic**: Use conditions wisely
4. **Performance**: Avoid heavy operations
5. **Error Handling**: Handle submission failures
6. **User Experience**: Don't block critical workflows
7. **Testing**: Test with various document states

## Related Nodes
- **ChatNext Assistant Message**: For follow-up messages
- **Document Event Trigger**: For other document events
- **ChatNext Assistant Multi Actions**: For action options
- **ChatNext Assistant Form Question**: For additional data

## Technical Notes
- Triggers after successful submission
- Has access to full document context
- Runs in user session context
- Can modify document post-submission
- Respects user permissions
- Handles bulk submissions
- Supports async operations
- Logs all interactions

---

**Last Updated:** August 30, 2024 at 08:32:50 PM
