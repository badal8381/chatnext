<!-- Last Updated: 2025-04-21 09:30:27.083482 -->
# Manual Trigger

## Overview
The Manual Trigger node allows users to manually start a workflow for a specific document. This is one of the most commonly used trigger types, enabling on-demand workflow execution through user action.

**Category**: Triggers
**Type**: Trigger Node
**Label**: Manual Trigger

## When to Use
Use Manual Trigger when you want to:
- Start a workflow from a button click on a document
- Allow users to initiate processes on-demand
- Create approval workflows that users can start manually
- Build document processing workflows that users control
- Test workflows during development

## Configuration Fields

### 1. Label
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: A descriptive label for this trigger that will appear in the workflow builder interface.

**Best Practices**:
- Use clear, action-oriented labels like "Start Approval Process" or "Send for Review"
- Keep labels concise but descriptive
- Include the document type if multiple triggers exist

**Example Values**:
- "Submit for Manager Approval"
- "Start Invoice Processing"
- "Request Quote Review"

### 2. Select Doctype
**Field Type**: Select (Dropdown)
**Required**: Yes
**Data Source**: All available DocTypes in the system

**Description**: Choose which document type this manual trigger will be available for.

**How it Works**:
- The dropdown fetches all DocTypes from your system
- Once selected, this trigger will appear as an action button on documents of this type
- Users with appropriate permissions can click the button to start the workflow

**Common DocTypes**:
- Sales Invoice
- Purchase Order
- Task
- Lead
- Opportunity
- Custom DocTypes specific to your business

**Important Notes**:
- The trigger will only appear on documents the user has read access to
- Consider document permissions when designing workflows
- The selected DocType determines what document data is available in the workflow

### 3. Identifier
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: A unique identifier to distinguish between multiple manual triggers on the same DocType.

**When to Use**:
- When you have multiple manual triggers for the same DocType
- To create different workflows for different scenarios on the same document
- For role-based workflow variations

**Example Scenarios**:
1. **Multiple Approval Levels**:
   - Identifier: "manager_approval"
   - Identifier: "director_approval"
   - Identifier: "ceo_approval"

2. **Different Processing Types**:
   - Identifier: "standard_processing"
   - Identifier: "expedited_processing"
   - Identifier: "special_handling"

**Naming Conventions**:
- Use lowercase with underscores
- Be descriptive but concise
- Avoid special characters
- Consider prefixing with department or process type

### 4. Node Label (Hidden Field)
**Field Type**: Hidden
**Calculated**: Yes
**Formula**: `value = data.label`

**Description**: Automatically populated from the Label field for internal use.

**Note**: This field is not visible to users but is used internally for node identification.

## Variables Available in Workflow

When a Manual Trigger is activated, the following variables are automatically available in the workflow:

### Standard Variables

#### `doc`
**Type**: Object
**Description**: The complete document data that triggered the workflow

**Structure**:
```javascript
{
  "doctype": "Sales Invoice",
  "name": "SINV-0001",
  "customer": "ABC Company",
  "total": 5000,
  "status": "Draft",
  // All other document fields...
}
```

**Usage in Actions**:
- Reference with `{{doc.fieldname}}`
- Example: `{{doc.customer}}` returns "ABC Company"
- Nested fields: `{{doc.items.0.item_code}}` for first item

#### `event`
**Type**: String
**Value**: "manual_trigger"

**Description**: Identifies the trigger type for conditional logic.

**Usage**:
- Use in conditional nodes to handle different trigger types
- Useful for multi-trigger workflows

#### `trigger_user_id`
**Type**: String
**Description**: Email/ID of the user who clicked the trigger button

**Example**: "john.doe@company.com"

**Usage**:
- Send notifications to the triggering user
- Track who initiated the workflow
- Use for approval routing based on initiator

#### `workflow_name`
**Type**: String
**Description**: The name/ID of the current workflow instance

**Usage**:
- Reference in logs or notifications
- Create links back to the workflow
- Track workflow execution

#### `task_name`
**Type**: String
**Description**: The current task ID within the workflow

**Usage**:
- Debugging and tracking
- Creating unique identifiers
- Logging execution steps

## Setting Up Manual Trigger

### Step 1: Add to Workflow
1. Open the Funnel Builder
2. Drag "Manual Trigger" from the Triggers section
3. Drop it at the start of your workflow

### Step 2: Configure
1. **Set Label**: Enter a descriptive label
2. **Select DocType**: Choose the target document type
3. **Set Identifier** (optional): Add if multiple triggers needed
4. Click Submit to save configuration

### Step 3: Connect Actions
1. Connect the trigger to your first action node
2. The workflow will start from this action when triggered

### Step 4: Publish Workflow
1. Save and publish your workflow
2. The trigger button will appear on documents of the selected type

## User Experience

### For End Users
1. **Locating the Trigger**:
   - Open a document of the configured DocType
   - Look for a button with your trigger label
   - Usually appears in the document's action menu or toolbar

2. **Triggering the Workflow**:
   - Click the trigger button
   - Confirm the action if prompted
   - The workflow starts immediately

3. **Feedback**:
   - User typically sees a success message
   - The document may update to show workflow status
   - Notifications may be sent based on workflow design

### Permissions Required
- User must have read access to the document
- User must have permission to execute the funnel
- Additional workflow-specific permissions may apply

## Common Use Cases

### 1. Approval Workflows
**Scenario**: Submit expense reports for approval
**Setup**:
- DocType: "Expense Claim"
- Label: "Submit for Approval"
- Identifier: "expense_approval"

**Workflow**: Trigger → Check Amount → Route to Approver → Send Notification

### 2. Document Processing
**Scenario**: Convert quote to order
**Setup**:
- DocType: "Quotation"
- Label: "Convert to Sales Order"
- Identifier: "quote_to_order"

**Workflow**: Trigger → Validate Quote → Create Order → Update Status → Notify Sales

### 3. Communication Workflows
**Scenario**: Send invoice to customer
**Setup**:
- DocType: "Sales Invoice"
- Label: "Email to Customer"
- Identifier: "send_invoice"

**Workflow**: Trigger → Generate PDF → Compose Email → Send → Log Communication

### 4. Data Validation
**Scenario**: Validate and clean customer data
**Setup**:
- DocType: "Customer"
- Label: "Validate Information"
- Identifier: "data_validation"

**Workflow**: Trigger → Check Required Fields → Validate Email → Format Phone → Update Record

## Best Practices

### 1. Naming and Organization
- Use consistent naming patterns across triggers
- Group related triggers with prefixes
- Document trigger purpose in descriptions

### 2. User Interface
- Place trigger buttons logically on the document
- Use clear, action-oriented button labels
- Provide confirmation dialogs for critical actions

### 3. Error Handling
- Always include error handling nodes after the trigger
- Provide clear error messages to users
- Log failures for debugging

### 4. Performance
- Keep initial actions after trigger lightweight
- Use async processing for heavy operations
- Provide progress feedback for long-running workflows

### 5. Security
- Validate user permissions in the workflow
- Don't expose sensitive data in trigger labels
- Audit trail important trigger activations

## Troubleshooting

### Trigger Button Not Appearing
**Possible Causes**:
1. Workflow not published
2. User lacks permissions
3. Wrong DocType selected
4. Identifier mismatch

**Solutions**:
- Verify workflow is published and active
- Check user role permissions
- Confirm DocType matches document
- Review identifier configuration

### Workflow Not Starting
**Possible Causes**:
1. Connection issues between nodes
2. First action node has errors
3. Workflow execution queue is full

**Solutions**:
- Check node connections in builder
- Test first action node independently
- Monitor workflow execution logs
- Check system performance

### Variables Not Available
**Possible Causes**:
1. Incorrect variable syntax
2. Document not fully loaded
3. Field doesn't exist on DocType

**Solutions**:
- Use correct syntax: `{{doc.fieldname}}`
- Ensure document is saved before triggering
- Verify field names match DocType fields

## Advanced Usage

### Multiple Triggers on Same Document
```
Trigger 1: "Quick Approval" (identifier: "quick")
Trigger 2: "Full Review" (identifier: "full")
Trigger 3: "Escalate" (identifier: "escalate")
```

Each trigger can start different workflow paths while operating on the same document.

### Conditional Visibility
While the trigger configuration doesn't support conditions directly, you can:
1. Use client scripts to show/hide trigger buttons
2. Add validation in the first workflow node
3. Use role-based permissions to control access

### Trigger Chaining
One manual trigger can initiate a workflow that creates documents with their own manual triggers, creating a chain of user-initiated processes.

## Integration with Other Nodes

### Common Next Nodes
1. **Conditional Node**: Route based on document data
2. **Send Notification**: Alert relevant parties
3. **Update Document**: Change document status
4. **Create Task**: Generate follow-up tasks
5. **Send Email**: Communicate with stakeholders

### Data Flow Example
```
Manual Trigger (Sales Order)
    ↓ (doc, trigger_user_id)
Check Inventory
    ↓ (doc, inventory_status)
[If Available] → Confirm Order → Send Confirmation
[If Not Available] → Create Purchase Order → Notify Procurement
```

## Limitations

1. **Single Document**: Operates on one document at a time
2. **User Initiated**: Requires manual action, not automatic
3. **Synchronous Start**: Cannot be scheduled or delayed
4. **UI Dependent**: Requires user interface access

## Related Nodes

- **Document Event Trigger**: For automatic triggering on document events
- **Cron Trigger**: For scheduled workflow execution
- **Email Trigger**: For email-initiated workflows
- **On Funnel Trigger**: For workflow-to-workflow triggering

---

**Last Updated:** April 21, 2025 at 09:30:27 AM
