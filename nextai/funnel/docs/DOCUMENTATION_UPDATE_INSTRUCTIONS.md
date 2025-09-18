# Documentation Update Instructions for AI Assistant

## Purpose
This file contains instructions for updating the NextAI Funnel node documentation when nodes are modified in the codebase.

**Note**: All paths in this document are relative to your Frappe bench directory. The helper scripts automatically detect your current location and work from any directory within your bench or app.

## Context
- **System**: NextAI Funnel Workflow Builder
- **Total Nodes**: 85 documented nodes
- **Source of Truth**: `apps/nextai/nextai/fixtures/funnel_node.json`
- **Documentation Location**: `apps/nextai/nextai/funnel/docs/nodes/`

## Key Documentation Files to Reference

### Master Documentation
- **INDEX.md** - Complete index of all nodes with categories
- **README.md** - Architecture overview and system design
- **node_reference.md** - Quick reference for all nodes
- **developer_guide.md** - Technical implementation details

### Category Documentation
- **triggers.md** - All trigger nodes overview
- **actions.md** - All action nodes overview
- **awaiting_actions.md** - All awaiting action nodes overview

### Example Node Documentation (Good References)
- **nodes/send_template_whatsapp.md** - Well-structured WhatsApp action
- **nodes/email_trigger.md** - Comprehensive trigger documentation
- **nodes/whatsapp_question_email.md** - Detailed awaiting action example
- **nodes/create_doctype.md** - Document operation with technical details

## Node Implementation Code Locations

### Python Function Files
The actual Python implementation for nodes is organized by element type:

1. **Trigger Nodes**:
   - Location: `apps/nextai/nextai/funnel/doctype/funnel_task/triggers/`
   - File naming: `[node_name].py`
   - Example: `manual_trigger.py`, `whatsapp_trigger.py`, `email_trigger.py`

2. **Action Nodes**:
   - Location: `apps/nextai/nextai/funnel/doctype/funnel_task/actions/`
   - File naming: `[node_name].py`
   - Example: `send_template_whatsapp.py`, `create_doctype.py`, `send_mail.py`

3. **Awaiting Action Nodes**:
   - Location: `apps/nextai/nextai/funnel/doctype/funnel_task/awaiting_actions/`
   - File naming: `[node_name].py`
   - Example: `whatsapp_question_email.py`, `on_email_reply.py`

### Function Naming Convention
Each Python file contains a main function with the same name as the node:
```python
# In file: actions/send_template_whatsapp.py
def send_template_whatsapp(action_node, variables):
    # Implementation
    return {}
```

### Key Implementation Details to Check

When updating documentation, check the Python code for:

1. **Required Parameters**: What the function expects from `node_data`
2. **Variable Creation**: New variables added to the `variables` dict
3. **Error Handling**: What exceptions might be raised
4. **External Dependencies**: Which APIs or services are used
5. **Return Values**: What the function returns

### Example Code Review Process

For `send_template_whatsapp` node:

1. **Open the implementation file**:
   `apps/nextai/nextai/funnel/doctype/funnel_task/actions/send_template_whatsapp.py`

2. **Check function signature**:
   ```python
   def send_template_whatsapp(action_node, variables):
   ```

3. **Identify required fields from code**:
   ```python
   node_data = json.loads(action_node.data)
   template = node_data["whatsapp_template"]  # Required field
   whatsapp_id = node_data["whatsapp_id"]     # Required field
   attachment_file = node_data.get("attachment_file")  # Optional field
   ```

4. **Check variables created**:
   ```python
   variables["sent_templated_message"] = message.as_dict()
   variables["contact_name"] = contact.name
   ```

5. **Note any validations or transformations**:
   ```python
   if len(whatsapp) < 10:
       raise Exception('Invalid whatsapp id (length less than 10)')
   ```

### Utility Functions Location

Common utility functions used across nodes:
- **Format Variables**: `apps/nextai/nextai/funnel/doctype/funnel_task/utils/format_with_variables.py`
- **WhatsApp Utilities**: `apps/nextai/nextai/api/webhook/whatsapp.py`
- **Email Utilities**: Various email-related functions in Frappe framework

### Main Execution Engine
- **File**: `apps/nextai/nextai/funnel/doctype/funnel_task/funnel_task.py`
- **Key Functions**:
  - `execute_task()`: Main task execution
  - `execute_node()`: Individual node execution
  - `queue_execute_pending_tasks()`: Task queue management

## How to Identify Nodes Needing Updates

1. **Check Modified Timestamps**:
   - Each node in `funnel_node.json` has a `"modified"` field
   - Each documentation file has a raw timestamp in an HTML comment at the very first line
   - Simply compare the raw timestamps - exact string match

2. **Example Check**:
   ```python
   # In funnel_node.json:
   "modified": "2025-01-23 17:14:27.258749"

   # First line in nodes/node_name.md:
   <!-- Last Updated: 2025-01-23 17:14:27.258749 -->

   # The human-readable version is still shown at the bottom:
   **Last Updated:** January 23, 2025 at 05:14:27 PM
   ```

3. **Comparison Method**:
   - Read the first line of the markdown file
   - Extract timestamp from `<!-- Last Updated: ... -->`
   - Compare directly with `modified` field from funnel_node.json
   - If strings don't match exactly, the documentation needs updating

4. **Helper Python Script for Checking Updates**:

   A helper script `check_documentation_updates.py` is provided in this directory to check which nodes need documentation updates.

   **Features:**
   - Compares timestamps between funnel_node.json and documentation files
   - Can check all nodes or a specific node
   - Automatically detects your bench/app path from current directory
   - Shows category-wise breakdown of documentation status
   - Handles missing files gracefully

   **Script Location:** `apps/nextai/nextai/funnel/docs/check_documentation_updates.py`

   **Key Functions in the script:**
   - `get_node_timestamps()` - Extracts all timestamps from funnel_node.json
   - `get_doc_timestamp(node_name)` - Gets timestamp from a documentation file
   - `check_all_nodes()` - Returns status of all node documentation
   - `get_specific_node(node_name)` - Checks a specific node's status

5. **Quick Check Commands**:

   **From bench directory:**
   ```bash
   cd [your-bench-path]
   python3 apps/nextai/nextai/funnel/docs/check_documentation_updates.py
   ```

   **From app directory:**
   ```bash
   cd [your-bench-path]/apps/nextai
   python3 nextai/funnel/docs/check_documentation_updates.py
   ```

   **Check specific node:**
   ```bash
   python3 check_documentation_updates.py send_template_whatsapp
   ```

   **The script automatically detects your location** - works from:
   - Bench root directory
   - Inside apps/nextai directory
   - Any subdirectory within the nextai app

6. **Script Features**:
   - Checks file existence before reading
   - Handles missing files gracefully
   - Shows category-wise breakdown
   - Can check individual nodes
   - Returns clear status indicators
   - Works even when funnel_node.json is large

## Documentation Structure

### Individual Node Documentation (`/nodes/[node_name].md`)
Each node documentation file should contain:

1. **HTML Comment** (First line): `<!-- Last Updated: [raw timestamp] -->` for easy comparison
2. **Title** (H1): Human-readable node label
3. **Overview**: Brief description of what the node does
4. **Category and Type**:
   - Category: From funnel_node.json
   - Type: Trigger/Action/Awaiting Action
   - Element Type: From funnel_node.json
5. **Configuration Fields**: Extract from `form_data` JSON in funnel_node.json
6. **Variables Usage**:
   - Input variables the node accepts
   - Output variables the node creates (from `created_variables` field)
7. **Common Use Cases**: 3-4 practical examples
8. **Best Practices** (optional): Tips for using the node effectively
9. **Technical Notes** (optional): Implementation details
10. **Last Updated**: Formatted timestamp

### Date Format
Always format dates as: `**Last Updated:** [Month Day, Year at HH:MM:SS AM/PM]`
Example: `**Last Updated:** January 23, 2025 at 05:14:27 PM`

**Important**: Include seconds in the timestamp to ensure exact matching with funnel_node.json timestamps. This prevents false positives when checking for needed updates.

## Step-by-Step Update Process

### 1. Identify Changed Nodes
```bash
# Compare timestamps between funnel_node.json and documentation
# Look for nodes where funnel_node.json modified > doc Last Updated
```

### 1.5. Study Existing Documentation First
Before updating any documentation, review similar nodes to understand the documentation style:

1. **Reference Similar Nodes**:
   - For a new WhatsApp node, check existing WhatsApp nodes in `apps/nextai/nextai/funnel/docs/nodes/`
   - For trigger nodes, review other trigger documentation like `manual_trigger.md`, `email_trigger.md`
   - For action nodes, see `send_mail.md`, `create_doctype.md` for formatting patterns

2. **Understand the Structure**:
   - Note how configuration fields are documented
   - See how variables are formatted with `{{variable}}` syntax
   - Observe the level of detail in use cases and examples
   - Check how technical notes are written

3. **Maintain Consistency**:
   - Use the same heading structure
   - Follow the established tone (professional but accessible)
   - Keep similar depth of explanation
   - Use consistent formatting for field types and descriptions

### 1.6. Deep Dive into All Related Files
Before documenting, understand the complete implementation by checking ALL related files:

1. **Primary Python Implementation**:
   ```bash
   # Based on element_type from funnel_node.json:
   # - Trigger: nextai/funnel/doctype/funnel_task/triggers/[node_name].py
   # - Action: nextai/funnel/doctype/funnel_task/actions/[node_name].py
   # - Awaiting Action: nextai/funnel/doctype/funnel_task/awaiting_actions/[node_name].py
   ```

2. **Search for Related Files**:
   ```bash
   # Search for all files mentioning this node
   grep -r "node_name" apps/nextai --include="*.py" --include="*.js" --include="*.json"

   # Look for imported utilities
   grep -r "from.*import" [node_implementation_file.py]

   # Check for JavaScript implementations
   find apps/nextai -name "*.js" | xargs grep -l "node_name"
   ```

3. **Check These Common Locations**:
   - **Utility Functions**: `nextai/funnel/doctype/funnel_task/utils/`
   - **API Endpoints**: `nextai/api/` (especially for WhatsApp, email nodes)
   - **JavaScript Files**: `nextai/public/js/` or `nextai/funnel/doctype/funnel_task/`
   - **Test Files**: Look for `test_[node_name].py` or nodes in test fixtures
   - **Configuration**: Check if node uses any `.json` config files
   - **Templates**: Some nodes might use `.html` or `.jinja` templates

4. **Understand the Full Algorithm**:
   - **Entry Point**: How is the node function called from funnel_task.py?
   - **Data Flow**: What data comes in via `action_node` and `variables`?
   - **External Calls**: What APIs, databases, or services does it interact with?
   - **Error Handling**: What exceptions can be raised?
   - **Side Effects**: Files created, emails sent, database updates?
   - **Return Values**: What gets returned and stored in variables?

5. **Check Dependencies**:
   ```python
   # In the implementation file, note all imports:
   # - Frappe framework functions
   # - Custom utility functions
   # - Third-party libraries
   # - Other node functions it might call
   ```

6. **Trace the Execution Path**:
   - Start from `funnel_task.py` → `execute_node()`
   - Follow to the specific node function
   - Track all function calls within
   - Note any async/queue operations
   - Check if it triggers other nodes

### 1.7. Review Implementation Details
After finding all related files, analyze the code:

⚠️ **CRITICAL**: Do NOT start documenting until you fully understand:
- The complete algorithm and logic flow
- All input/output transformations
- Error conditions and edge cases
- Integration points with other systems
- Any hidden dependencies or side effects

If unclear about any aspect, investigate further by:
- Reading test files if available
- Checking git history for context
- Looking at similar node implementations
- Tracing through the execution in funnel_task.py

### 2. Extract Node Information
From `funnel_node.json`, extract:
- `name`: Node identifier
- `label`: Human-readable name
- `category`: Node category
- `element_type`: Trigger/Action/Awaiting Action
- `form_data`: JSON string containing FormIO configuration
- `created_variables`: Variables the node outputs
- `modified`: Timestamp for Last Updated

### 3. Parse FormIO Configuration
The `form_data` field contains a JSON string with FormIO components. Extract:
- Text fields (`type: "textfield"`)
- Checkboxes (`type: "checkbox"`)
- Select dropdowns (`type: "select"`)
- Textareas (`type: "textarea"`)
- Number fields (`type: "number"`)

For each component, note:
- `label`: Field display name
- `key`: Variable name
- `validate.required`: Whether field is required
- `defaultValue`: Default value if any
- `description`: Field description
- `conditional`: When field is shown/hidden

### 4. Update Documentation Content

#### For Configuration Updates:
- Update the "Configuration Fields" section with new/changed fields
- Ensure field types and descriptions are accurate
- Note any conditional visibility rules

#### For Variable Updates:
- Update "Variables Usage" section
- Add new output variables from `created_variables`
- Document any new input variables from form fields

#### For Category/Type Changes:
- Update the "Category and Type" section
- Adjust categorization in index files if needed

### 5. Update Timestamps
Update both the raw comment and formatted timestamp:

1. **Update or add the HTML comment on the first line**:
```html
<!-- Last Updated: 2025-01-23 17:14:27.258749 -->
```
(Use exact timestamp from funnel_node.json)

2. **Update the formatted timestamp at the bottom**:
```markdown
---

**Last Updated:** January 23, 2025 at 05:14:27 PM
```
(Human-readable format with seconds)

## Example Update Scenario

If `send_template_whatsapp` node was modified:

1. **Check funnel_node.json**:
   ```json
   {
     "name": "send_template_whatsapp",
     "label": "Send Template",
     "modified": "2025-01-30 10:30:00.000000",
     "form_data": "...",
     "created_variables": "[]"
   }
   ```

2. **Check current documentation**:
   Look at `/nodes/send_template_whatsapp.md`
   Current: `**Last Updated:** August 30, 2024 at 08:32 PM`

3. **Parse form_data** to identify new fields (e.g., `attachment_file` field added)

4. **Update documentation**:
   - Add new field to Configuration Fields section
   - Update Variables Usage if needed
   - Update Last Updated to: `**Last Updated:** January 30, 2025 at 10:30 AM`

## Important Notes

1. **Never Delete Existing Content**: Only update what has changed
2. **Preserve Documentation Style**: Maintain consistent formatting
3. **Check Related Nodes**: Some changes might affect related nodes
4. **Variable Names**: Use `{{variable}}` syntax in documentation
5. **Field Types**: Map FormIO types to user-friendly names:
   - `textfield` → "Text field"
   - `textarea` → "Textarea"
   - `checkbox` → "Checkbox"
   - `select` → "Select dropdown"
   - `number` → "Number field"

## Category Files to Update

When adding new nodes or changing categories:
- `/docs/actions.md` - Action nodes
- `/docs/triggers.md` - Trigger nodes
- `/docs/awaiting_actions.md` - Awaiting Action nodes
- `/docs/INDEX.md` - Master index
- `/docs/node_reference.md` - Quick reference

## Validation Checklist

After updating documentation:
- [ ] Last Updated timestamp matches funnel_node.json
- [ ] All new fields are documented
- [ ] Variable names use {{}} syntax
- [ ] Examples are updated if affected
- [ ] Category placement is correct
- [ ] File name matches node name

## Common Field Patterns

### WhatsApp Phone Field:
```markdown
### WhatsApp ID
- **Field Type**: Text field (required)
- **Description**: WhatsApp phone number or variable
- **Format**: Phone number with country code
- **Example**: `{{contact_phone}}` or `919876543210`
```

### Template Parameters:
```markdown
### Template Parameters
- **Field Type**: Dynamic list
- **Description**: Parameters for WhatsApp template
- **Format**: Array of parameter objects
- **Supports**: Variables with {{}} syntax
```

### File Attachments:
```markdown
### Attachment File
- **Field Type**: Text field (optional)
- **Description**: File ID or path for attachment
- **Accepts**: File ID from Frappe or file path
- **Example**: `file-id-123` or `/files/document.pdf`
```

## Additional Important Considerations

### Database and DocType References
- If node creates/updates DocTypes, verify the DocType structure in Frappe
- Check for custom fields that might be referenced
- Note any permission requirements

### Queue and Background Jobs
- Check if node uses `frappe.enqueue()` or background jobs
- Document any async behavior or delays
- Note if results appear immediately or after processing

### Error Messages and User Feedback
- Document common error scenarios users might encounter
- Include troubleshooting tips in documentation
- Note any validation messages from the FormIO configuration

### Integration with External Services
- Document API keys or credentials needed (without exposing actual keys)
- Note rate limits or quotas
- Include setup prerequisites (e.g., WhatsApp Business API setup)

### Performance Considerations
- Note if node processes large datasets
- Document any timeout limits
- Mention if node is resource-intensive

### Version Compatibility
- Check if node depends on specific Frappe/ERPNext versions
- Note any deprecated features being used
- Document minimum requirements

### Node Connections and Flow
- Document which nodes commonly connect to this node
- Note if this node is typically used in specific workflow patterns
- Mention any nodes that this node might trigger or wait for

### Special Variables and Context
- Check for special variables like `{{contact_name}}`, `{{workflow_id}}`
- Note if node requires specific variables to be set by previous nodes
- Document any variables that persist through the workflow

### Security Considerations
- Note if node handles sensitive data (passwords, API keys, personal info)
- Document any security validations performed
- Mention if node requires specific user roles or permissions

### Debugging Tips
- Common issues users face with this node
- How to check if the node executed successfully
- Where to find logs or error details in Frappe

### Edge Cases and Limitations
- Maximum file sizes for file-handling nodes
- Character limits for text fields
- Number ranges for numeric inputs
- Special characters that might cause issues

### UI/UX Considerations
- How the node appears in the visual workflow builder
- Any special visual indicators or icons
- Conditional UI elements based on configuration

## Error Prevention

1. **Always read funnel_node.json first** to get the source data
2. **Check if node already has documentation** before creating new
3. **Preserve existing examples and use cases** unless outdated
4. **Format dates consistently** using the specified format
5. **Test variable syntax** - ensure {{}} format is used
6. **Verify field names match exactly** - FormIO keys are case-sensitive
7. **Check for conditional fields** - Document when fields appear/disappear
8. **Test with actual node** if possible before finalizing documentation

---

**Note**: This instruction file is for AI assistant use when updating Funnel node documentation. Always refer to funnel_node.json as the source of truth for node configurations.