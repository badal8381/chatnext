<!-- Last Updated: 2024-11-21 16:57:09.283934 -->
# ChatNext Assistant Document Approval

## ⚠️ DEPRECATED NODE
**Warning**: This node is deprecated and no longer maintained. While it may still function, it is recommended to use alternative approval workflow nodes instead.

## Overview
The ChatNext Assistant Document Approval node was designed to create approval workflows for documents through the ChatNext assistant interface. It allows/allowed documents to be presented for approval or rejection by specific users or roles.

**Category**: ChatNext Assistant
**Type**: Action Node (Awaiting)
**Label**: Ask Doc Approval
**Status**: DEPRECATED - DO NOT USE

## Why Deprecated
This node has been deprecated because:
- Better approval mechanisms are available
- Maintenance has been discontinued
- May have compatibility issues with newer versions
- Alternative nodes provide enhanced functionality

## Original Purpose
This node was intended to:
- Present documents for approval/rejection
- Route approvals to specific users or roles
- Display document fields for review
- Capture approval decisions with comments
- Support both user-specific and role-based approvals
- Integrate with ChatNext Assistant for interactive approvals

## Configuration Fields (Historical Reference)

### 1. Select Doctype
**Field Type**: Select (Dropdown)
**Required**: Yes
**Purpose**: Selected the document type requiring approval

### 2. Doc Name
**Field Type**: Text Field
**Required**: Yes
**Purpose**: Specified the document to be approved

### 3. Get Approval from Role
**Field Type**: Checkbox
**Required**: No
**Default**: False
**Purpose**: Toggle between user-specific and role-based approval

### 4. User Id (Conditional)
**Field Type**: Text Field
**Required**: Yes (when role_approval is false)
**Visible When**: Get Approval from Role = False
**Purpose**: Specific user who needs to approve

### 5. Role Name (Conditional)
**Field Type**: Text Field
**Required**: Yes (when role_approval is true)
**Visible When**: Get Approval from Role = True
**Purpose**: Role that can approve the document

### 6. Required Fields
**Field Type**: Text Field
**Required**: No
**Purpose**: Fields to display during approval

### 7. Open ChatNext Assistant
**Field Type**: Checkbox
**Required**: No
**Default**: False
**Purpose**: Whether to open ChatNext Assistant interface

## Output Handles
This node had multiple output paths:
- **approved**: Continues when document is approved (bottom handle, label "A")
- **rejected**: Continues when document is rejected (right handle, label "R")

## Recommended Alternatives

### For Document Approvals
1. **Use Custom Approval Workflows**: Build approval logic with conditional nodes
2. **ChatNext Assistant Multi Actions**: Present approve/reject as actions
3. **Form-based Approvals**: Use form questions for approval data
4. **Role-based Routing**: Use conditional logic with user roles

### Modern Approval Pattern
Instead of this deprecated node, use:
```
1. Fetch Document →
2. ChatNext Multi Actions (Approve/Reject) →
3. Conditional Node (Route based on decision) →
4. Update Document Status
```

## Migration Guide

### If You're Currently Using This Node

#### Step 1: Identify Usage
Find all workflows using this node:
- Search for "chatnext_assistant_document_approval" in workflows
- Document the approval logic needed

#### Step 2: Replace with Alternative Pattern

**Old Pattern**:
```
Document Approval Node → [Approved Path] or [Rejected Path]
```

**New Pattern**:
```
1. ChatNext Assistant Multi Actions
   - Action 1: Approve
   - Action 2: Reject
   - Action 3: Request More Info
2. Store decision in variable
3. Conditional Node to route based on decision
4. Update document accordingly
```

#### Step 3: Configure New Nodes

**Multi Actions Configuration**:
```
Title: "Document Approval Required"
Message: "Please review document {{doc_name}}"
Actions:
- Label: "Approve", Value: "approved"
- Label: "Reject", Value: "rejected"
- Label: "Request Changes", Value: "changes"
Variable: approval_decision
```

**Conditional Routing**:
```
If {{approval_decision}} == "approved":
  → Update Status to Approved
  → Send Approval Notification
If {{approval_decision}} == "rejected":
  → Update Status to Rejected
  → Send Rejection Notification
```

## Historical Use Cases

### 1. Invoice Approval
Previously used for:
- Presenting invoices for approval
- Routing to finance team
- Capturing approval with comments

### 2. Leave Request Approval
Previously used for:
- Manager approval of leave requests
- HR secondary approval
- Automatic status updates

### 3. Purchase Order Approval
Previously used for:
- Amount-based approval routing
- Multi-level approvals
- Budget verification

## Why Alternative Approaches Are Better

### 1. More Flexibility
- Custom approval flows
- Multiple approval options beyond approve/reject
- Conditional routing based on complex logic

### 2. Better User Experience
- Modern UI components
- Mobile-friendly interfaces
- Rich interaction options

### 3. Enhanced Features
- Comments and attachments
- Delegation capabilities
- Audit trail improvements
- Real-time notifications

## If You Must Use This Node

### Critical Warnings
1. **No Support**: This node receives no updates or bug fixes
2. **Compatibility**: May break with system updates
3. **Security**: May not receive security patches
4. **Performance**: Not optimized for current system

### Minimal Configuration
If absolutely necessary:
1. Select the DocType
2. Enter Doc Name (can use variables like {{doc.name}})
3. Choose between user or role approval
4. Enter User ID or Role Name accordingly
5. List Required Fields (comma-separated)
6. Decide if ChatNext Assistant should open

## Troubleshooting Legacy Implementations

### Common Issues
1. **Node Not Working**: Likely due to deprecated dependencies
2. **Approval Not Routing**: Check output handle connections
3. **User Not Notified**: Notification system may have changed
4. **Fields Not Displaying**: Field API may have been updated

### Debug Steps
1. Check browser console for errors
2. Verify user/role exists and is active
3. Confirm document exists and is accessible
4. Test with simple approval first
5. Consider immediate migration to new pattern

## Future Removal Notice
This node may be completely removed in future versions. Plan migration immediately to avoid workflow disruption.

## Support and Questions
For help migrating from this deprecated node:
1. Review alternative approval patterns
2. Test new implementation thoroughly
3. Document your approval requirements
4. Consult current best practices

## Summary
**DO NOT USE THIS NODE FOR NEW WORKFLOWS**. It exists only for backward compatibility and will be removed. Migrate existing workflows to modern alternatives as soon as possible.

---

**Last Updated:** November 21, 2024 at 04:57:09 PM
