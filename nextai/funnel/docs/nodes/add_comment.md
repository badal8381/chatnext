<!-- Last Updated: 2024-08-30 20:32:51.655089 -->
# Add Comment

## Overview
The Add Comment node allows you to automatically add comments to any document in your system. This is useful for logging workflow activities, adding status updates, providing context, or creating an audit trail of automated processes.

**Category**: Utilities
**Type**: Action Node
**Label**: Add Comment

## When to Use
Use the Add Comment node when you need to:
- Log workflow progress on a document
- Add automatic status updates
- Create audit trails for compliance
- Provide context about automated actions
- Add notes from AI or calculation results
- Document approval decisions or rejections
- Track when certain conditions were met

## Configuration Fields

### 1. Select Doctype
**Field Type**: Select (Dropdown)
**Required**: No
**Default**: Empty
**Data Source**: All DocTypes in the system

**Description**: Choose the document type where you want to add the comment. This dropdown fetches all available DocTypes from your system.

**How It Works**:
- If left empty, the node will use the DocType from the workflow context (if available)
- When selected, it defines which type of document will receive the comment
- The DocType must exist and be accessible to the workflow user

**Variable Usage**:
- Can use variables: `{{doc.doctype}}`
- Example: If processing a Sales Invoice, you might use `{{doc.doctype}}` to dynamically set this

**Common DocTypes**:
- Task
- Issue
- Sales Invoice
- Purchase Order
- Lead
- Customer
- Any custom DocType

### 2. Name
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: The specific document name/ID where the comment will be added.

**How It Works**:
- Enter the exact document name (e.g., "TASK-001", "SINV-2024-001")
- If the document doesn't exist, the node will fail
- Must match an existing document of the selected DocType

**Variable Usage**:
- Commonly uses variables from workflow context
- `{{doc.name}}` - Uses the document that triggered the workflow
- `{{task_name}}` - Uses a task name from previous nodes
- `{{created_doc.name}}` - Uses a document created earlier in workflow

**Examples**:
- Static: `TASK-001`
- Dynamic: `{{doc.name}}`
- From variable: `{{invoice_id}}`
- Concatenated: `INV-{{year}}-{{number}}`

### 3. Comment
**Field Type**: Text Area (Multi-line)
**Required**: No
**Default**: Empty

**Description**: The actual comment text to be added to the document.

**How It Works**:
- Supports multi-line text
- Can include variables for dynamic content
- HTML formatting is typically escaped for security
- Comments appear in the document's comment thread with timestamp and user info

**Variable Usage**:
You can create dynamic comments using variables:
- `Workflow started by {{trigger_user_id}}`
- `Status changed to {{new_status}} at {{timestamp}}`
- `Approval granted by {{approver_name}} with notes: {{approval_notes}}`
- `Calculated total: {{currency}} {{calculated_amount}}`

**Best Practices for Comments**:
1. **Be Descriptive**: Include relevant context
   - Good: "Invoice approved by John Doe on 2024-01-15. Amount: $5,000"
   - Bad: "Approved"

2. **Use Timestamps**: Include when actions occurred
   - Example: `Process completed at {{current_datetime}}`

3. **Include User Context**: Show who triggered or approved
   - Example: `Initiated by {{trigger_user_id}} from {{source_system}}`

4. **Add Workflow Context**: Reference the workflow
   - Example: `[Workflow: {{workflow_name}}] Automated processing complete`

**Comment Examples**:

**For Approval Workflows**:
```
✅ Approved by {{approver_name}}
Department: {{department}}
Amount: {{currency}} {{amount}}
Approval Level: {{approval_level}}
Notes: {{approval_comments}}
```

**For Error Logging**:
```
⚠️ Workflow Error Detected
Error: {{error_message}}
Node: {{failed_node}}
Time: {{timestamp}}
Action Required: Manual review needed
```

**For Status Updates**:
```
📋 Status Update
Previous Status: {{old_status}}
New Status: {{new_status}}
Changed By: Automated Workflow
Reason: {{status_change_reason}}
```

**For Audit Trail**:
```
🔍 Audit Log Entry
Action: {{action_type}}
User: {{user_email}}
IP Address: {{ip_address}}
Timestamp: {{audit_timestamp}}
Details: {{audit_details}}
```

## Variables Available

### Input Variables
The node can access all variables from the workflow context:

- `{{doc}}` - The current document object
- `{{doc.fieldname}}` - Any field from the current document
- `{{trigger_user_id}}` - User who triggered the workflow
- `{{workflow_name}}` - Name of the running workflow
- `{{task_name}}` - Current task identifier
- Any custom variables set by previous nodes

### Output Variables
This node does not create new variables, but it does return:
- Success/failure status
- The comment that was added (for logging)

## Common Use Cases

### 1. Approval Workflow Documentation
**Scenario**: Document each approval step
```
Comment: "Level 1 Approval completed by {{manager_name}} on {{date}}.
Proceeding to Level 2 (Director) approval."
```

### 2. Error Handling and Recovery
**Scenario**: Log when errors occur and are resolved
```
Comment: "API call failed at {{time}}. Error: {{error_msg}}.
Retrying attempt {{retry_count}} of 3."
```

### 3. Calculation Results
**Scenario**: Store calculated values
```
Comment: "Discount Calculation:
Original Price: {{original_price}}
Discount Rate: {{discount_rate}}%
Final Price: {{final_price}}
Savings: {{savings_amount}}"
```

### 4. Integration Logs
**Scenario**: Track external system interactions
```
Comment: "Synced with CRM system
CRM ID: {{crm_id}}
Sync Status: {{sync_status}}
Last Updated: {{sync_timestamp}}"
```

### 5. Compliance Documentation
**Scenario**: Create audit trails
```
Comment: "Compliance Check Performed
Regulation: {{regulation_name}}
Check Result: {{compliance_status}}
Verified By: System Automation
Certificate: {{certificate_number}}"
```

## Best Practices

### 1. Comment Structure
- Start with a clear identifier (emoji or prefix)
- Include timestamp information
- Add user context when relevant
- Keep comments concise but informative

### 2. Variable Validation
- Ensure variables exist before using them
- Provide fallback values for optional variables
- Test with sample data before production

### 3. Performance Considerations
- Avoid adding too many comments in loops
- Batch comments when possible
- Consider comment size limits

### 4. Security
- Don't include sensitive data (passwords, tokens)
- Sanitize user input variables
- Be careful with personal information

### 5. Maintenance
- Use consistent comment formats across workflows
- Document comment structure for team members
- Regular cleanup of old comments if needed

## Troubleshooting

### Comment Not Appearing
**Possible Causes**:
1. Document name doesn't exist
2. DocType mismatch
3. Permissions issue
4. Workflow execution failed before comment node

**Solutions**:
- Verify document exists with exact name
- Check DocType spelling and case
- Ensure workflow user has comment permissions
- Check workflow execution logs

### Variables Not Replaced
**Possible Causes**:
1. Variable doesn't exist in context
2. Incorrect variable syntax
3. Variable is null or undefined

**Solutions**:
- Use correct syntax: `{{variable_name}}`
- Check previous nodes set the variable
- Add error handling for missing variables
- Test with debug mode to see available variables

### Special Characters Issues
**Possible Causes**:
1. Unescaped quotes in comment text
2. HTML tags being interpreted
3. Unicode characters not supported

**Solutions**:
- Escape special characters properly
- Use plain text instead of HTML
- Test with various character sets

## Advanced Usage

### Conditional Comments
While the node doesn't have built-in conditions, you can:
1. Use conditional nodes before this node
2. Build dynamic comments with inline conditions
3. Use multiple comment nodes for different scenarios

### Comment Threading
- Comments are added to the document's comment thread
- They appear chronologically with other manual and automated comments
- Each comment shows the user who added it (workflow user)

### Integration with Notifications
Comments can trigger notifications if:
- Document has subscribers
- Notification rules are configured
- @mentions are included in comments

### Bulk Comments
For multiple documents:
1. Use within a loop node
2. Iterate through document list
3. Add comments to each document

## Limitations

1. **Text Only**: No rich media attachments
2. **No Editing**: Comments cannot be edited after creation
3. **Character Limit**: Subject to system comment length limits
4. **No Private Comments**: All comments are visible to users with access

## Related Nodes

- **Send Notification**: For real-time alerts
- **Update DocType**: To change document fields
- **Create Task**: To create follow-up tasks
- **Send Mail**: To send email notifications
- **Add Tags to Doc**: To add categorization

## Performance Tips

1. **Avoid Loops**: Don't add comments in tight loops
2. **Batch Processing**: Group multiple updates when possible
3. **Async Execution**: Comments are added synchronously
4. **Cache Variables**: Reuse calculated values

## Security Considerations

1. **Data Privacy**: Don't log sensitive information
2. **User Permissions**: Respect document access controls
3. **Input Validation**: Sanitize variable content
4. **Audit Compliance**: Follow regulatory requirements

## Examples in Different Contexts

### Sales Process
```
Comment: "Quote {{quote_number}} converted to Sales Order {{so_number}}.
Customer: {{customer_name}}
Value: {{order_value}}
Expected Delivery: {{delivery_date}}"
```

### HR Process
```
Comment: "Leave Application {{leave_id}} processed.
Employee: {{employee_name}}
Type: {{leave_type}}
Days: {{leave_days}}
Status: {{approval_status}}"
```

### Manufacturing
```
Comment: "Production Order {{po_number}} status update:
Item: {{item_code}}
Completed Qty: {{completed_qty}}/{{total_qty}}
Completion: {{completion_percentage}}%"
```

### Support Ticket
```
Comment: "Ticket escalated to Level {{escalation_level}}
Priority changed from {{old_priority}} to {{new_priority}}
SLA Status: {{sla_status}}
Assigned to: {{assigned_team}}"
```

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
