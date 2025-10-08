<!-- Last Updated: 2024-08-30 20:32:51.121952 -->
# Execute Python

## Overview
The Execute Python node executes custom Python code within the workflow. It provides Python capabilities for data processing and custom logic within a sandboxed environment. The code runs with security restrictions using Frappe's safe_exec. **No imports are allowed** - only built-in Python functions can be used.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Perform data transformations and calculations
- Implement custom business logic
- Process and manipulate variables
- Apply conditional logic to workflow data
- Format and validate data
- Perform date/time calculations
- Process lists and dictionaries
- Create derived variables from existing data

## Configuration Fields

### Node Label
- **Field Type**: Text field (optional)
- **Description**: Custom label for the node in the workflow

### Python Code
- **Field Type**: Code editor (required)
- **Language**: Python
- **Description**: Python code to execute
- **Note**: Variables are accessible and modifiable via `variables` dictionary
- **Default**: `# do required updates\n# update variable e.g.\n# variables["test"] = "test"`

### Execute Immediately
- **Field Type**: Checkbox
- **Key**: `skip_queue_and_execute_immediately`
- **Description**: Execute node immediately without queuing
- **Default**: False

### Execute as User
- **Field Type**: Text field (optional)
- **Key**: `execute_current_node_as_user`
- **Description**: Execute the node as a specific user (email or username)

## Variables Usage

### Input Variables
- All workflow variables accessible via `variables` dictionary
- Access: `variables.get('variable_name')` or `variables['variable_name']`
- Modify: `variables['new_variable'] = value`
- **Note**: `frappe` module is NOT available (disabled for security)

### Output Variables
- The function's return value is stored as the result
- Can return any Python type (dict, list, string, number, etc.)
- Modified variables persist in the workflow

## Common Use Cases

### 1. Variable Manipulation
```python
# Access existing variables
order_amount = variables.get('order_amount', 0)
tax_rate = variables.get('tax_rate', 0.1)

# Calculate and store new variables
variables['tax_amount'] = order_amount * tax_rate
variables['total_amount'] = order_amount + variables['tax_amount']

# Return a result
return {'status': 'calculated', 'total': variables['total_amount']}
```

### 2. Data Processing
```python
# Process list of items
items = variables.get('items', [])
processed_items = []

for item in items:
    if item.get('quantity', 0) > 0:
        processed_items.append({
            'name': item.get('name'),
            'total': item.get('quantity') * item.get('price', 0)
        })

variables['processed_items'] = processed_items
variables['items_count'] = len(processed_items)

return processed_items
```

### 3. String Manipulation
```python
# Format and process strings
first_name = variables.get('first_name', '')
last_name = variables.get('last_name', '')
email = variables.get('email', '')

# Create formatted values
variables['full_name'] = f"{first_name} {last_name}".strip()
variables['username'] = email.split('@')[0] if '@' in email else email
variables['domain'] = email.split('@')[1] if '@' in email else ''

return variables['full_name']
```

### 4. Conditional Logic
```python
# Implement business rules
status = variables.get('status', '')
amount = variables.get('amount', 0)
customer_type = variables.get('customer_type', 'regular')

# Apply business logic
if status == 'approved' and amount > 1000:
    if customer_type == 'premium':
        variables['discount'] = amount * 0.15
    else:
        variables['discount'] = amount * 0.05
else:
    variables['discount'] = 0

variables['final_amount'] = amount - variables['discount']
return variables['final_amount']
```

### 5. Working with Built-in Functions
```python
# No imports allowed - use built-in functions only

# String and number operations
text = variables.get('text', '')
variables['uppercase'] = text.upper()
variables['word_count'] = len(text.split())

# List operations with built-ins
numbers = variables.get('numbers', [])
if numbers:
    variables['maximum'] = max(numbers)
    variables['minimum'] = min(numbers)
    variables['sum_total'] = sum(numbers)
    variables['average'] = sum(numbers) / len(numbers)

# Type conversions
value = variables.get('value', '0')
try:
    variables['as_integer'] = int(value)
    variables['as_float'] = float(value)
except ValueError:
    variables['conversion_error'] = 'Invalid number format'

return True
```

## Best Practices

1. **Variable Access**: Always use `variables.get()` with defaults to handle missing values
2. **Error Handling**: Use try-except blocks for robust error handling
3. **Security**: Code runs in sandboxed environment - frappe module not available
4. **Performance**: Avoid heavy computations that might timeout
5. **Return Values**: Always return something meaningful for debugging
6. **Variable Updates**: Remember to update `variables` dictionary for persistence
7. **Documentation**: Comment your code for maintainability
8. **Testing**: Test with various input scenarios including empty/None values

## Related Nodes
- **Variable Filter**: For conditional branching with Python expressions
- **Frappe Exec Dotted Path**: For calling specific Frappe functions with full access
- **Data to Doc**: For creating Frappe documents
- **Call API**: For making external API calls
- **Execute JavaScript**: For JavaScript-based transformations

## Technical Notes
- Runs in sandboxed environment using Frappe's `safe_exec`
- **No imports allowed** - Cannot use `import` or `from...import` statements
- `frappe` module is set to None for security reasons
- Limited to Python built-in functions only (no datetime, json, math, etc.)
- Variables must be accessed/modified via `variables` dictionary
- Code is wrapped in a function context automatically
- Errors are caught and logged in workflow history
- Memory and execution time limits apply
- For full Python capabilities with imports, use **Frappe Exec Dotted Path** node instead

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
