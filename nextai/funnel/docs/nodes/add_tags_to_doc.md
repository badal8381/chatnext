<!-- Last Updated: 2024-08-30 20:32:51.493395 -->
# Add Tags to Doc

## Overview
The Add Tags to Doc node allows you to automatically add tags to any document in your system. Tags are useful for categorization, filtering, reporting, and organizing documents. This node enables dynamic tagging based on workflow conditions and data.

**Category**: Utilities
**Type**: Action Node
**Label**: Add Tags to Document

## When to Use
Use the Add Tags to Doc node when you need to:
- Categorize documents automatically based on criteria
- Add status tags for easy filtering
- Mark documents for follow-up actions
- Create dynamic categorization based on workflow logic
- Tag documents for reporting and analytics
- Add compliance or audit tags
- Mark priority levels or urgency
- Group related documents together

## Configuration Fields

### 1. Doctype
**Field Type**: Text Field
**Required**: Yes
**Default**: Empty

**Description**: The type of document you want to add tags to.

**How It Works**:
- Enter the exact DocType name (case-sensitive)
- The DocType must exist in your system
- Common DocTypes include Task, Issue, Lead, Customer, Sales Invoice, etc.

**Variable Usage**:
- Can use variables from workflow context
- `{{doc.doctype}}` - Use the DocType from the current document
- `{{target_doctype}}` - Use a variable set earlier in the workflow
- Direct text: `Task`, `Sales Invoice`, `Customer`

**Examples**:
- Static: `Task`
- Dynamic: `{{doc.doctype}}`
- Variable: `{{selected_doctype}}`

**Important Notes**:
- DocType names are case-sensitive
- Must match exactly as defined in the system
- Custom DocTypes are supported

### 2. Docname
**Field Type**: Text Field
**Required**: Yes
**Default**: Empty

**Description**: The specific document name/ID to which tags will be added.

**How It Works**:
- Enter the exact document name (e.g., "TASK-001", "CUST-00123")
- Document must exist in the specified DocType
- Tags will be appended to existing tags (won't replace them)

**Variable Usage**:
- `{{doc.name}}` - Current document from workflow
- `{{created_document}}` - Document created in previous node
- `{{customer_id}}` - Custom variable from workflow
- Direct value: `TASK-001`

**Examples**:
- Static: `TASK-2024-001`
- From trigger: `{{doc.name}}`
- From variable: `{{invoice_number}}`
- Concatenated: `{{prefix}}-{{number}}`

**Validation**:
- Document must exist
- User must have write permissions
- Document must not be cancelled/deleted

### 3. Tags
**Field Type**: Text Area (Multi-line)
**Required**: Yes
**Default**: Empty

**Description**: The tags to add to the document. Enter one tag per line or separate with commas.

**How It Works**:
- Each line becomes a separate tag
- Alternatively, use comma-separated values
- Tags are trimmed of whitespace
- Duplicate tags are automatically filtered
- Empty lines are ignored
- Special characters are allowed but should be used carefully

**Variable Usage**:
You can create dynamic tags using variables:
```
{{status}}-priority
urgent-{{department}}
{{year}}-{{quarter}}
{{category}}_{{subcategory}}
region-{{sales_region}}
```

**Format Options**:

**Line-Separated** (Recommended):
```
high-priority
needs-review
2024-Q1
customer-vip
```

**Comma-Separated**:
```
high-priority, needs-review, 2024-Q1, customer-vip
```

**Dynamic Examples**:
```
{{priority}}-priority
{{workflow_name}}
status-{{current_status}}
assigned-{{assigned_to}}
due-{{due_date}}
```

**Tag Naming Best Practices**:
1. **Use Consistent Format**: Choose a naming convention and stick to it
   - Good: `status-pending`, `status-approved`, `status-rejected`
   - Bad: `pending`, `Approved`, `REJECTED`

2. **Include Context**: Make tags self-explanatory
   - Good: `priority-high`, `dept-sales`, `year-2024`
   - Bad: `high`, `sales`, `2024`

3. **Avoid Special Characters**: Use hyphens or underscores
   - Good: `follow-up`, `needs_review`
   - Bad: `follow up`, `needs@review`, `needs#review`

4. **Keep It Short**: Tags should be concise
   - Good: `urgent`, `vip-customer`
   - Bad: `this-document-needs-urgent-attention-from-management`

## Variables Available

### Input Variables
Access all workflow context variables:
- `{{doc}}` - Current document object
- `{{doc.field_name}}` - Any field from the current document
- `{{trigger_user_id}}` - User who triggered the workflow
- `{{workflow_name}}` - Current workflow name
- Custom variables from previous nodes

### Output Variables
This node returns:
- Success/failure status
- List of tags that were added
- Document name that was tagged

## Common Use Cases

### 1. Priority Tagging
**Scenario**: Tag documents based on value or urgency
```
Tags:
priority-{{priority_level}}
value-{{value_category}}
sla-{{sla_status}}
```

**Example Output**:
- `priority-high`
- `value-above-10k`
- `sla-critical`

### 2. Status Workflow
**Scenario**: Tag documents as they move through stages
```
Tags:
stage-{{current_stage}}
reviewed-by-{{reviewer}}
{{approval_status}}
{{timestamp}}
```

### 3. Department Categorization
**Scenario**: Add department and team tags
```
Tags:
dept-{{department}}
team-{{team_name}}
manager-{{manager_id}}
cost-center-{{cost_center}}
```

### 4. Time-Based Tagging
**Scenario**: Add temporal tags for reporting
```
Tags:
year-{{current_year}}
quarter-{{current_quarter}}
month-{{current_month}}
week-{{week_number}}
fiscal-{{fiscal_period}}
```

### 5. Compliance Tagging
**Scenario**: Mark documents for compliance tracking
```
Tags:
compliance-required
audit-{{audit_year}}
regulation-{{regulation_type}}
review-pending
certified-{{certification_date}}
```

### 6. Customer Segmentation
**Scenario**: Tag based on customer attributes
```
Tags:
customer-{{customer_tier}}
region-{{customer_region}}
industry-{{industry_type}}
account-{{account_type}}
```

### 7. Automated Classification
**Scenario**: Use AI or logic to classify and tag
```
Tags:
sentiment-{{sentiment_analysis}}
category-{{auto_category}}
risk-{{risk_level}}
action-{{recommended_action}}
```

## Best Practices

### 1. Tag Strategy
- **Establish Naming Conventions**: Document and share tag formats
- **Use Hierarchical Structure**: `category-subcategory-detail`
- **Limit Tag Count**: Don't over-tag documents (5-10 tags ideal)
- **Regular Cleanup**: Remove obsolete tags periodically

### 2. Performance
- **Batch Operations**: Group tagging operations when possible
- **Avoid Loops**: Don't tag in tight loops without delays
- **Cache Tag Lists**: Reuse tag sets for similar documents

### 3. Consistency
- **Standardize Formats**: Always lowercase or always title case
- **Document Standards**: Create a tag dictionary
- **Validate Tags**: Check against allowed tag list if needed

### 4. Search Optimization
- **Searchable Tags**: Use tags that help in searching
- **Avoid Redundancy**: Don't duplicate information in fields
- **Meaningful Tags**: Make tags human-readable

## Troubleshooting

### Tags Not Being Added
**Possible Causes**:
1. Document doesn't exist
2. DocType name incorrect
3. No write permissions
4. Document is cancelled
5. Invalid tag format

**Solutions**:
- Verify document exists with exact name
- Check DocType spelling and case sensitivity
- Ensure workflow user has tagging permissions
- Check document status
- Validate tag format (no invalid characters)

### Duplicate Tags
**Possible Causes**:
1. Tag already exists on document
2. Multiple nodes adding same tag
3. Workflow running multiple times

**Solutions**:
- System automatically prevents duplicates
- Check workflow logic for redundancy
- Add conditions to prevent re-tagging

### Variable Not Replaced
**Possible Causes**:
1. Variable doesn't exist
2. Incorrect syntax
3. Variable is empty/null

**Solutions**:
- Use correct syntax: `{{variable}}`
- Check variable is set in previous nodes
- Provide default values for optional variables
- Test with debug logging

## Advanced Usage

### Conditional Tagging
Create dynamic tag sets based on conditions:
```
{{amount > 10000 ? "high-value" : "standard"}}
{{days_overdue > 0 ? "overdue" : "current"}}
{{risk_score > 75 ? "high-risk" : "low-risk"}}
```

### Tag Combinations
Build complex categorization:
```
{{department}}-{{priority}}-{{status}}
Results in: sales-high-pending
```

### Tag Arrays from Variables
If you have a list variable:
```
{{tag_list}}
Where tag_list = ["urgent", "review", "Q1-2024"]
```

### Integration with Filters
Tags added can be used for:
- List view filters
- Report filters
- Dashboard widgets
- Automated workflows triggers

## Examples by Industry

### Healthcare
```
Tags:
patient-{{patient_category}}
urgency-{{triage_level}}
department-{{medical_dept}}
insurance-{{insurance_status}}
```

### E-commerce
```
Tags:
order-{{order_status}}
shipping-{{shipping_method}}
payment-{{payment_status}}
customer-{{customer_segment}}
```

### Manufacturing
```
Tags:
batch-{{batch_number}}
quality-{{quality_status}}
line-{{production_line}}
shift-{{shift_number}}
```

### Education
```
Tags:
course-{{course_code}}
semester-{{semester}}
grade-{{grade_level}}
status-{{enrollment_status}}
```

## Performance Considerations

1. **Tag Limit**: Systems may have limits on tags per document
2. **Index Impact**: Many tags can affect search performance
3. **Storage**: Tags consume database space
4. **Processing**: Adding many tags is slower than few

## Security Notes

1. **Permissions**: Users need write access to add tags
2. **Tag Visibility**: Tags are visible to all with document access
3. **Sensitive Data**: Avoid putting sensitive info in tags
4. **Audit Trail**: Tag additions are logged in document history

## Integration Points

### With Other Nodes
- **After Create DocType**: Tag newly created documents
- **After Update DocType**: Tag after status changes
- **With Conditional Node**: Tag based on conditions
- **Before Send Notification**: Tag for notification routing

### With System Features
- **Filters**: Tags appear in list view filters
- **Reports**: Use tags for report grouping
- **Search**: Tags are searchable
- **Workflows**: Other workflows can trigger on tags

## Limitations

1. **No Tag Removal**: This node only adds tags, doesn't remove
2. **No Tag Renaming**: Cannot rename existing tags
3. **Text Only**: Tags are text strings only
4. **No Tag Metadata**: Cannot add properties to tags
5. **No Private Tags**: All tags are visible to document viewers

## Related Nodes

- **Add Comment**: For adding detailed notes
- **Update DocType**: For changing document fields
- **Send Notification**: Alert about tagged documents
- **Create Task**: Create tasks for tagged items
- **Var Filter**: Filter documents by tags

## Common Patterns

### Progressive Tagging
```
Node 1: Add initial tags (status-new)
Node 2: Process document
Node 3: Add result tags (processed-success)
Node 4: Add timestamp tag (completed-2024-01-15)
```

### Hierarchical Tagging
```
Tags:
level1-{{main_category}}
level2-{{sub_category}}
level3-{{specific_type}}
```

### Multi-dimensional Tagging
```
Tags:
temporal-{{time_dimension}}
geographic-{{location}}
organizational-{{department}}
financial-{{cost_center}}
```

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
