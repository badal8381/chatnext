<!-- Last Updated: 2024-11-29 03:40:32.860377 -->
# ChatNext Assistant Trigger

## Overview
The ChatNext Assistant Trigger node initiates workflows from within the Frappe interface by adding action buttons to pages. It allows users to trigger ChatNext Assistant conversations from various locations including doctypes, workspaces, or specific routes. This trigger creates context-aware entry points for assistant workflows.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Trigger
- **Element Type**: Trigger
- **Trigger Event**: `chatnext_assistant_trigger`

## When to Use It
Use this node when you need to:
- Add assistant triggers to specific pages
- Create context-aware workflow entry points
- Enable assistant interactions from doctypes
- Add action buttons to workspaces
- Trigger workflows from custom routes
- Create page-specific assistant actions
- Enable document-specific assistance
- Implement regex-based triggers

## Configuration Fields

### Name of Action
- **Field Type**: Text field (required)
- **Description**: The name/label of the action trigger
- **Used as**: Node label and button text (if button label not specified)

### Page Type
- **Field Type**: Select dropdown (required)
- **Options**:
  - **DocType**: Trigger on document type pages
  - **DocList**: Trigger on list views
  - **Workspace**: Trigger on workspace pages
  - **Specific Route**: Trigger on exact route match
  - **Regex**: Trigger on regex pattern match
  - **All**: Trigger on all pages

### Doctype
- **Field Type**: Select dropdown (required when page type is DocType/DocList)
- **Visible When**: Page Type = "doctype" or "doclist"
- **Data Source**: Dynamic list from `/api/resource/DocType`
- **Description**: Select the document type to attach trigger to

### Route
- **Field Type**: Text field (required when page type is route)
- **Visible When**: Page Type = "route"
- **Description**: Specific route path to trigger on

### Route Regex
- **Field Type**: Text field (required when page type is regex)
- **Visible When**: Page Type = "regex"
- **Description**: Regex pattern to match routes

### Workspace
- **Field Type**: Select dropdown (required when page type is workspace)
- **Visible When**: Page Type = "workspace"
- **Data Source**: Dynamic list from `/api/resource/Workspace`
- **Description**: Select workspace to attach trigger to

### Button Display Options

#### Show as Button
- **Field Type**: Checkbox
- **Visible When**: Page Type = "doctype" and doctype is selected
- **Label Template**: "Show as Button in all '{{doctype}}' docs"
- **Description**: Display as action button on documents

#### Button Label
- **Field Type**: Text field (optional)
- **Visible When**: Show as Button = true
- **Default**: Uses "Name of Action" if empty
- **Description**: Custom label for the button

### Visibility Conditions

#### Add Button Visibility Condition
- **Field Type**: Checkbox
- **Visible When**: Show as Button = true
- **Description**: Add conditional visibility based on field values

#### Doc Field to Check
- **Field Type**: Select dropdown (required when visibility condition enabled)
- **Visible When**: Visibility Condition = true
- **Data Source**: Dynamic from `/api/method/nextai.funnel.doctype.funnel_task.api.get_doc_fields`
- **Description**: Field to check for visibility condition

#### Field Value to Check
- **Field Type**: Text field (required when visibility condition enabled)
- **Visible When**: Visibility Condition = true
- **Description**: Comma-separated list of values to show button
- **Example**: "Draft, Open, In Progress"

## Variables Usage

### Context Variables Available
- `{{doc}}`: Current document data (when triggered from doctype)
- `{{route}}`: Current route path
- `{{workspace}}`: Workspace name (when triggered from workspace)
- `{{user}}`: Current user information
- `{{page_type}}`: Type of page trigger activated from

## Common Use Cases

### 1. Document Action Button
```
Name of Action: "Process Invoice"
Page Type: DocType
Doctype: Sales Invoice
Show as Button: true
Button Label: "Process with Assistant"
Visibility Condition: true
Doc Field: status
Field Values: Draft, Submitted
```

### 2. Workspace Assistant
```
Name of Action: "HR Assistant"
Page Type: Workspace
Workspace: HR
```

### 3. List View Actions
```
Name of Action: "Bulk Update"
Page Type: DocList
Doctype: Customer
```

### 4. Custom Route Trigger
```
Name of Action: "Dashboard Assistant"
Page Type: Specific Route
Route: /app/dashboard
```

### 5. Pattern-Based Trigger
```
Name of Action: "Report Helper"
Page Type: Regex
Route Regex: ^/app/query-report/.*
```

## Best Practices

### Trigger Placement
1. **Strategic Positioning**: Place triggers where users need assistance
2. **Context Awareness**: Use page context for relevant help
3. **Clear Labeling**: Use descriptive action names
4. **Conditional Display**: Show only when relevant
5. **Performance**: Avoid too many triggers on single page

### Visibility Management
1. **Status-Based**: Show based on document status
2. **Permission-Aware**: Respect user permissions
3. **Field Conditions**: Use appropriate field checks
4. **Multiple Values**: Support comma-separated values
5. **Fallback Options**: Handle missing fields gracefully

### User Experience
1. **Clear Actions**: Make trigger purpose obvious
2. **Consistent Placement**: Maintain button position consistency
3. **Visual Hierarchy**: Don't overwhelm interface
4. **Loading States**: Show progress indicators
5. **Error Handling**: Graceful failure messages

## Related Nodes
- **Assistant Message**: First message after trigger
- **Assistant Text Question**: Collect additional context
- **Assistant Multi Actions**: Present action options
- **Variable Filter**: Process trigger context
- **Data to Doc**: Save trigger interactions
- **Assistant Public Trigger**: For public access
- **Manual Trigger**: For manual workflow start
- **Document Event Trigger**: For automatic triggers

## Technical Notes
- Integrates with Frappe's page router
- Supports dynamic button injection
- Handles page context extraction
- Maintains session state across pages
- Supports multiple triggers per page
- Implements permission checks
- Uses event-based activation
- Supports conditional rendering
- Handles route pattern matching
- Integrates with workspace system

---

**Last Updated:** November 29, 2024 at 03:40:32 AM
