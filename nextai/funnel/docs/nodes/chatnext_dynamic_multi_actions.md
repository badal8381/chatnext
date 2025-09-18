<!-- Last Updated: 2025-09-05 17:24:25.981855 -->
# ChatNext Dynamic Multi Actions

## Overview
The ChatNext Dynamic Multi Actions node provides dynamic action selection based on approval matrices within the ChatNext Assistant interface. It allows workflows to dynamically present different action options based on predefined approval policies, enabling flexible decision trees and approval workflows that adapt to different contexts and requirements.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action
- **Error Handle**: Supported

## When to Use It
Use this node when you need to:
- Implement dynamic approval workflows
- Present different actions based on approval policies
- Create adaptive decision trees
- Route workflows through approval matrices
- Enable conditional action paths
- Implement role-based action selection
- Create dynamic approval chains
- Handle complex approval scenarios

## Configuration Fields

### Select Manually
- **Field Type**: Checkbox
- **Default**: false
- **Position**: Right-aligned label
- **Description**: Enable manual selection of approval matrix

### Select Approval Matrix
- **Field Type**: Select dropdown (autocomplete)
- **Visible When**: Select Manually = true
- **Data Source**: Dynamic from `/api/method/nextai.funnel.apis.fetch_data.get_searched_doc_list`
- **Filter**: `doctype=Approval Policy Matrix&limit=20.523&fields=name,matrix_name`
- **Template Display**: `{{name}} ({{matrix_name}})`
- **Search Enabled**: Yes
- **Sort By**: name
- **Description**: Choose the approval policy matrix to determine available actions

## Variables Usage

### Input Variables
- `{{approval_context}}`: Context for approval decision
- `{{user_role}}`: Current user's role for matrix selection
- `{{document_value}}`: Value or amount for approval thresholds
- `{{request_type}}`: Type of request requiring approval
- `{{previous_approvals}}`: History of previous approvals

### Output Variables
The node dynamically generates outputs based on the selected approval matrix actions.

## Common Use Cases

### 1. Purchase Order Approval
```
Select Manually: true
Select Approval Matrix: "PO Approval Matrix"
```
- Routes based on purchase order value
- Different approvers for different amounts
- Multiple approval levels

### 2. Leave Request Processing
```
Select Manually: false (automatic based on context)
```
- Automatically selects leave approval matrix
- Routes to appropriate manager
- Handles different leave types

### 3. Expense Claim Approval
```
Select Manually: true
Select Approval Matrix: "Expense Approval Policy"
```
- Multi-level expense approval
- Department-specific routing
- Amount-based escalation

### 4. Document Release Workflow
```
Select Manually: true
Select Approval Matrix: "Document Release Matrix"
```
- Quality check approvals
- Department head sign-offs
- Final release authorization

### 5. Customer Credit Approval
```
Select Manually: false
```
- Automatic credit limit approval
- Risk-based routing
- Multiple stakeholder approval

## Best Practices

### Matrix Selection
1. **Clear Naming**: Use descriptive matrix names
2. **Documentation**: Document each matrix's purpose
3. **Version Control**: Track matrix changes
4. **Testing**: Test all approval paths
5. **Fallback Options**: Include default approval paths

### Workflow Design
1. **Logical Flow**: Design intuitive approval flows
2. **Escalation Paths**: Define clear escalation routes
3. **Timeout Handling**: Set approval timeouts
4. **Delegation**: Allow approval delegation
5. **Audit Trail**: Maintain approval history

### Performance
1. **Cache Matrices**: Cache frequently used matrices
2. **Optimize Queries**: Optimize matrix lookups
3. **Lazy Loading**: Load matrices on demand
4. **Batch Processing**: Process multiple approvals together
5. **Index Fields**: Index approval matrix fields

### User Experience
1. **Clear Instructions**: Provide clear approval instructions
2. **Status Updates**: Show approval status
3. **Notifications**: Send timely notifications
4. **Mobile Access**: Enable mobile approvals
5. **Quick Actions**: Provide quick approve/reject options

## Related Nodes
- **Assistant Multi Actions**: For static action selection
- **Assistant Document Approval**: For document-specific approvals
- **Variable Filter**: For filtering approval options
- **Send Notification**: For approval notifications
- **Update Doc**: For updating approval status
- **Trigger Funnel**: For triggering approval sub-workflows
- **Data to Doc**: For logging approval decisions
- **Assistant Message**: For approval confirmations

## Technical Notes
- Integrates with Approval Policy Matrix doctype
- Supports dynamic action generation
- Handles complex approval hierarchies
- Maintains approval state throughout workflow
- Supports parallel and sequential approvals
- Implements approval delegation mechanisms
- Provides approval history tracking
- Supports conditional approval logic
- Handles approval timeouts and escalations
- Integrates with user role permissions

## Approval Matrix Structure
The Approval Policy Matrix typically includes:
1. **Approval Levels**: Hierarchical approval stages
2. **Conditions**: Criteria for approval routing
3. **Approvers**: Users or roles who can approve
4. **Actions**: Available actions at each level
5. **Escalation Rules**: Timeout and escalation logic
6. **Delegation Rules**: Who can delegate approvals
7. **Notification Settings**: Communication preferences

## Error Handling
- Invalid matrix selection shows error message
- Missing approvers trigger escalation
- Timeout conditions activate fallback paths
- Circular approval detection prevents loops
- Permission errors are logged and reported
- Network failures trigger retry mechanisms
- Invalid conditions use default routing

---

**Last Updated:** September 05, 2025 at 05:24:25 PM
