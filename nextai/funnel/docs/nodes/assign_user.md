<!-- Last Updated: 2024-08-30 20:32:51.677750 -->
# Assign User

## Overview
The Assign User node automatically assigns a user to a document, creating accountability and ensuring follow-up actions. When a user is assigned to a document, they receive notifications and the document appears in their "Assigned to Me" list, making it easy to track responsibilities.

**Category**: Utilities
**Type**: Action Node
**Label**: Assign User

## When to Use
Use the Assign User node when you need to:
- Automatically assign tasks or documents to specific users
- Create accountability for document processing
- Route documents to the right person based on workflow logic
- Distribute workload among team members
- Escalate issues to managers or specialists
- Assign reviewers or approvers dynamically
- Create follow-up reminders for users
- Transfer ownership during workflow stages

## Configuration Fields

### 1. Select Doctype
**Field Type**: Select (Dropdown)
**Required**: No
**Default**: Empty
**Data Source**: All DocTypes in the system

**Description**: Choose the document type for the assignment. This dropdown fetches all available DocTypes from your system.

**How It Works**:
- If left empty, uses the DocType from workflow context
- Defines which type of document will have the assignment
- Must be a valid DocType that supports assignments

**Variable Usage**:
- `{{doc.doctype}}` - Use current document's type
- `{{target_doctype}}` - Use a variable from workflow
- Direct text: `Task`, `Issue`, `Sales Invoice`

**Common DocTypes for Assignment**:
- Task - For task management
- Issue - For support tickets
- Sales Invoice - For payment follow-up
- Purchase Order - For procurement processing
- Lead - For sales follow-up
- Opportunity - For deal management
- Project - For project ownership

**Important Notes**:
- Not all DocTypes support assignments
- DocType must have assignment capability enabled
- Custom DocTypes can be configured for assignments

### 2. Name
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: The specific document name/ID to which the user will be assigned.

**How It Works**:
- Enter exact document name (e.g., "TASK-001")
- Document must exist in the specified DocType
- Assignment creates a todo/notification for the user

**Variable Usage**:
- `{{doc.name}}` - Current document
- `{{created_task}}` - Task created earlier
- `{{ticket_number}}` - Support ticket ID
- Direct value: `TASK-2024-001`

**Examples**:
```
Static: TASK-001
From trigger: {{doc.name}}
From variable: {{invoice_id}}
Computed: {{prefix}}-{{number}}
```

**Validation**:
- Document must exist
- Document must not be cancelled
- Cannot assign to submitted documents (in some cases)

### 3. User Id
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: The email ID or username of the user to be assigned to the document.

**How It Works**:
- Enter user's email (most common)
- User must exist in the system
- User will receive notification upon assignment
- Document appears in user's todo list

**Variable Usage**:
Dynamic assignment based on workflow logic:
- `{{doc.owner}}` - Assign to document owner
- `{{manager_email}}` - Assign to manager
- `{{next_approver}}` - Assign to next approver in chain
- `{{sales_rep}}` - Assign to sales representative
- `{{support_agent}}` - Assign to support agent

**Assignment Strategies**:

**Role-Based**:
```
{{role.accounts_manager}}
{{role.sales_head}}
{{department.head_email}}
```

**Round-Robin** (with custom logic):
```
{{next_available_agent}}
{{least_loaded_user}}
```

**Escalation-Based**:
```
{{level_1_support}}
{{level_2_support}}
{{manager_of_{{current_assignee}}}}
```

**Geographic**:
```
{{region_manager_{{customer_region}}}}
{{branch_head_{{branch_code}}}}
```

**Important Considerations**:
- User must have appropriate permissions
- Email must be valid and active
- Consider user's workload
- Check user's availability (vacation, etc.)

## Variables Available

### Input Variables
The node can access:
- `{{doc}}` - Current document object
- `{{doc.field_name}}` - Any field from document
- `{{trigger_user_id}}` - Workflow initiator
- `{{workflow_name}}` - Current workflow
- Custom variables from previous nodes
- User lists or role mappings

### Output Variables
The node returns:
- Assignment success status
- Assigned user details
- Assignment timestamp
- Todo/notification created

## Common Use Cases

### 1. Task Distribution
**Scenario**: Assign tasks based on workload
```
DocType: Task
Name: {{new_task_id}}
User Id: {{get_least_busy_user()}}
```

**Workflow Logic**:
1. Create task
2. Check team availability
3. Assign to available member
4. Send notification

### 2. Approval Routing
**Scenario**: Route documents through approval chain
```
DocType: Purchase Order
Name: {{doc.name}}
User Id: {{get_approver_by_amount(doc.total)}}
```

**Dynamic Approver Selection**:
- Amount < 1000: Team Lead
- Amount < 10000: Manager
- Amount >= 10000: Director

### 3. Support Ticket Assignment
**Scenario**: Assign tickets based on category
```
DocType: Issue
Name: {{ticket_id}}
User Id: {{support_matrix[ticket_category]}}
```

**Category Mapping**:
- Technical: technical_support@company.com
- Billing: billing_support@company.com
- General: general_support@company.com

### 4. Sales Lead Distribution
**Scenario**: Distribute leads by territory
```
DocType: Lead
Name: {{doc.name}}
User Id: {{territory_manager[lead_territory]}}
```

### 5. Document Review Assignment
**Scenario**: Assign documents for review
```
DocType: Contract
Name: {{contract_id}}
User Id: {{legal_reviewer}}
```

### 6. Escalation Management
**Scenario**: Escalate overdue items
```
DocType: Task
Name: {{overdue_task}}
User Id: {{escalation_manager}}
```

## Best Practices

### 1. Assignment Strategy
- **Clear Ownership**: Assign to one person at a time
- **Availability Check**: Verify user is active
- **Load Balancing**: Distribute work evenly
- **Skill Matching**: Assign based on expertise

### 2. Notification Management
- **Immediate Alerts**: Assignments trigger notifications
- **Clear Context**: Include why document was assigned
- **Priority Indication**: Mark urgent assignments
- **Due Dates**: Set expectations for completion

### 3. Workflow Design
- **Sequential Assignment**: One person completes before next
- **Parallel Assignment**: Multiple people work simultaneously
- **Escalation Paths**: Define timeout and escalation
- **Reassignment Logic**: Handle user unavailability

### 4. User Experience
- **Clear Instructions**: Document what's expected
- **Context Preservation**: Include relevant information
- **Easy Access**: Ensure user can access document
- **Mobile Friendly**: Consider mobile notifications

## Advanced Configuration

### Dynamic User Selection

#### Based on Document Fields
```javascript
// Assign based on customer type
if (doc.customer_type == "VIP") {
    user_id = "senior_manager@company.com"
} else {
    user_id = "support@company.com"
}
```

#### Based on Time/Schedule
```javascript
// Assign based on shift
current_hour = new Date().getHours()
if (current_hour < 12) {
    user_id = "morning_shift@company.com"
} else {
    user_id = "evening_shift@company.com"
}
```

#### Based on Workload
```javascript
// Get user with least assignments
user_id = {{get_user_with_min_assignments()}}
```

#### Based on Skills
```javascript
// Match required skills
if (doc.requires_technical) {
    user_id = {{technical_expert}}
} else {
    user_id = {{general_support}}
}
```

## Troubleshooting

### Assignment Not Created
**Possible Causes**:
1. User doesn't exist
2. Invalid email format
3. Document doesn't exist
4. No assignment permissions
5. Document is cancelled/deleted

**Solutions**:
- Verify user email is correct
- Check user is active in system
- Confirm document exists
- Check workflow user permissions
- Verify document status

### User Not Receiving Notifications
**Possible Causes**:
1. Notification settings disabled
2. Email configuration issues
3. User preferences
4. System email queue problems

**Solutions**:
- Check user notification preferences
- Verify email account configuration
- Test email delivery
- Check email queue status

### Multiple Assignments Created
**Possible Causes**:
1. Workflow running multiple times
2. Loop without proper conditions
3. Duplicate assignment logic

**Solutions**:
- Add checks for existing assignments
- Implement idempotency
- Review workflow logic
- Add assignment limits

## Integration Examples

### With Other Nodes

#### After Document Creation
```
Create Task → Assign User → Send Notification
```

#### In Approval Workflow
```
Check Conditions → Assign Approver → Wait for Approval
```

#### With Escalation
```
Check Due Date → If Overdue → Assign to Manager
```

### With System Features

#### Todo List Integration
- Assignments appear in user's todo list
- Can set priority and due date
- Track completion status

#### Calendar Integration
- Assignments can show on calendar
- Set reminders
- Schedule follow-ups

#### Mobile App
- Push notifications for assignments
- Mobile todo list access
- Quick actions from mobile

## Performance Considerations

1. **Bulk Assignments**: Batch when assigning many documents
2. **User Lookup**: Cache user information
3. **Notification Queue**: Assignments queue notifications
4. **Database Impact**: Each assignment creates records

## Security and Permissions

1. **Assignment Rights**: User needs assignment permission
2. **Document Access**: Assigned user gets read access
3. **Notification Privacy**: Only assigned user sees todo
4. **Audit Trail**: Assignments are logged

## Limitations

1. **Single User**: Can only assign one user at a time
2. **No Role Assignment**: Cannot assign to roles/groups
3. **No Removal**: This node only adds assignments
4. **No Due Dates**: Due dates set separately
5. **No Priority**: Priority managed elsewhere

## Related Nodes

- **Add Comment**: Add notes about assignment
- **Send Notification**: Additional alerts
- **Update DocType**: Change document status
- **Create Task**: Create related tasks
- **Send Mail**: Send detailed instructions

## Common Patterns

### Approval Chain
```
Level 1: Assign to Team Lead
↓ (After approval)
Level 2: Assign to Manager
↓ (After approval)
Level 3: Assign to Director
```

### Round-Robin Assignment
```
Get Next User from Queue
→ Assign Document
→ Update Queue Position
→ Balance Workload
```

### Skill-Based Routing
```
Analyze Requirements
→ Match Skills Database
→ Find Available Expert
→ Assign to Expert
```

### Time-Based Escalation
```
Initial Assignment
→ Wait 24 Hours
→ Check if Completed
→ If Not: Assign to Manager
```

## Examples by Department

### Sales
```
New Lead → Assign to Sales Rep by Territory
Opportunity → Assign to Account Manager
Quote → Assign to Sales Manager for Approval
```

### Support
```
New Ticket → Assign by Category
Escalated → Assign to Senior Support
Critical → Assign to On-Call Engineer
```

### HR
```
Leave Request → Assign to Direct Manager
Recruitment → Assign to HR Recruiter
Onboarding → Assign to HR Coordinator
```

### Finance
```
Invoice → Assign to Accounts Receivable
Expense → Assign to Expense Approver
Budget → Assign to Finance Manager
```

## Tips for Effective Assignment

1. **Clear Ownership**: One person responsible at a time
2. **Timely Notifications**: Immediate assignment alerts
3. **Context Included**: Why and what needs to be done
4. **Follow-up Mechanism**: Track if acted upon
5. **Reassignment Logic**: Handle non-response
6. **Load Management**: Don't overload users
7. **Skill Matching**: Right person for the job
8. **Availability Checking**: Consider schedules
9. **Escalation Paths**: Define timeout actions
10. **Audit Trail**: Track all assignments

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
