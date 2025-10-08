<!-- Last Updated: 2025-01-23 18:22:14.030562 -->
# Filter Data

## Overview
The Filter Data node is a conditional branching node that evaluates data against specified criteria and routes the workflow to different paths based on the result. It supports both Python expressions and configurable filter conditions to make decisions in your workflow.

## Category and Type
- **Category**: Utilities
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Route workflow based on conditions
- Implement if-then logic in workflows
- Validate data before processing
- Check variable values against criteria
- Create conditional branches
- Implement business rules
- Filter records based on multiple conditions
- Apply conditional logic to variables
- Perform calculations for decision making
- Validate and clean data before branching

## Configuration Fields

### Node Label
- **Field Type**: Text field (optional)
- **Description**: Custom label for the node in the workflow

### Use Python Expression
- **Field Type**: Checkbox
- **Description**: Toggle between Python expression or filter conditions
- **Default**: False

### Python Expression
- **Field Type**: Code editor (required when checkbox is true)
- **Language**: Python
- **Description**: Python code that returns True or False
- **Note**: Variables are accessible via `variables` dictionary
- **Default**: `return True`
- **Visibility**: Only shown when "Use Python Expression" is checked

### Filters
- **Field Type**: Edit grid (required when checkbox is false)
- **Description**: List of filter conditions (evaluated with AND logic)
- **Visibility**: Only shown when "Use Python Expression" is unchecked
- **Components**:
  - **Variable**: Text field with autocomplete for workflow variables
  - **Match**: Select dropdown with options:
    - `equals`: Variable equals value exactly
    - `not_equals`: Variable does not equal value
    - `contains`: Variable contains value
    - `not_contains`: Variable does not contain value
    - `regex`: Variable matches regex pattern
  - **Value**: Text field for comparison value (supports variables)

## Output Handles

This node has **two output handles** for branching:
- **Yes Handle** (bottom): Workflow continues here if conditions pass
- **No Handle** (right): Workflow continues here if conditions fail

## Variables Usage

### Input Variables
- All workflow variables are accessible
- In Python mode: Access via `variables` dictionary
- In Filter mode: Use `{{variable_name}}` syntax

### Output Variables
- No new variables created
- Returns routing decision via `source_handle_id`

## Common Use Cases

### 1. Python Expression Mode
```python
# Check if amount is above threshold
return variables.get('amount', 0) > 1000

# Check multiple conditions
return variables.get('status') == 'active' and variables.get('verified') == True

# Complex validation
user = variables.get('user', {})
return user.get('age', 0) >= 18 and user.get('country') in ['US', 'CA', 'UK']

# String manipulation check
email = variables.get('email', '')
return email.endswith('@company.com') and len(email) > 5

# Date string validation (no imports allowed)
date_str = variables.get('date_string', '')
# Basic date format check without datetime module
parts = date_str.split('-') if date_str else []
if len(parts) == 3:
    year, month, day = parts
    return len(year) == 4 and 1 <= int(month) <= 12 and 1 <= int(day) <= 31
return False

# Array/List operations
items = variables.get('items', [])
active_items = [i for i in items if i.get('status') == 'active']
return len(active_items) > 0

# Calculations for routing
total = sum([item.get('amount', 0) for item in variables.get('items', [])])
return total > variables.get('threshold', 1000)
```

### 2. Filter Conditions Mode
```
Variable: {{customer_status}}
Match: equals
Value: premium
---
Variable: {{order_amount}}
Match: contains
Value: 100
---
Variable: {{email}}
Match: regex
Value: ^[a-zA-Z0-9._%+-]+@company\.com$
```

### 3. Workflow Routing Examples
- Route premium customers to special handling
- Skip steps if data is incomplete
- Send to error handling if validation fails
- Branch based on user preferences
- Implement A/B testing logic

## Best Practices

1. **Python Expression**:
   - Always return boolean (True/False)
   - Use `.get()` to handle missing variables
   - Keep expressions simple and readable
   - Add defensive checks for None values
   - Use try-catch for robust error handling
   - Validate inputs before processing
   - Avoid complex operations on large datasets

2. **Filter Conditions**:
   - All conditions must pass (AND logic)
   - Use regex for complex pattern matching
   - Test with edge cases and empty values
   - Consider case sensitivity in comparisons
   - Check variable types to prevent errors

3. **Workflow Design**:
   - Label both output paths clearly
   - Handle both Yes and No branches
   - Document decision logic
   - Consider error scenarios
   - Test with various input scenarios

4. **Performance**:
   - Keep Python expressions efficient
   - Avoid heavy computations in filters
   - Consider caching complex calculations

5. **Security**:
   - Never execute user input directly
   - Validate all external data
   - Be cautious with regex patterns

## Related Nodes
- **Execute Python**: For complex data processing and transformations
- **Switch**: For multiple branch conditions
- **Loop**: For iterative processing
- **Merge**: To rejoin branched paths
- **Data to Doc**: For document creation from variables
- **ChatGPT Message**: For AI-based transformations
- **Text Intent Detection**: For NLP-based filtering
- **Split Array**: For array processing

## Technical Notes
- Python expressions run in sandboxed environment using Frappe's `safe_exec`
- **No imports allowed** - Cannot import any modules (datetime, json, etc.)
- Filters are evaluated sequentially (stops at first failure)
- String comparisons are case-sensitive
- Regex uses Python's `re.compile()` and `.match()`
- Empty/None values are converted to strings for comparison
- All filter conditions must pass for "yes" branch (AND logic)
- `frappe` module is disabled in Python expressions for security
- Variables persist across workflow execution
- Error messages included in workflow logs
- Automatic type conversion where applicable
- The node returns `source_handle_id` as either "yes" or "no"
- Supports Python built-in functions and operations only

---

**Last Updated:** January 23, 2025 at 06:22:14 PM
