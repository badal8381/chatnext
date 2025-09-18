<!-- Last Updated: 2024-08-30 20:32:51.400670 -->
# Execute Frappe Function

## Overview
The Execute Frappe Function node executes Frappe framework functions using their dotted path notation. It provides access to any whitelisted Frappe function, enabling integration with core Frappe functionality and custom app methods.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Call Frappe framework functions
- Execute custom app methods
- Access Frappe utilities
- Trigger server scripts
- Call API methods
- Execute business logic
- Access database functions
- Integrate with Frappe modules

## Configuration Fields

### Function Configuration

#### Function Path
- **Field Type**: Text field (required)
- **Description**: Dotted path to function
- **Format**: module.submodule.function
- **Example**: frappe.utils.now

#### Arguments
- **Field Type**: JSON/Key-value pairs
- **Description**: Function arguments
- **Format**: JSON object or key-value pairs
- **Supports**: Variables

#### Keyword Arguments
- **Field Type**: JSON field
- **Description**: Named arguments (kwargs)
- **Format**: {"key": "value"}
- **Supports**: Variables

### Execution Options

#### Run As
- **Field Type**: Select dropdown
- **Options**:
  - Current user
  - System user
  - Specific user
- **Default**: Current user

#### Timeout
- **Field Type**: Number field
- **Default**: 30 seconds
- **Description**: Maximum execution time

#### Error Handling
- **Field Type**: Select dropdown
- **Options**:
  - Stop on error
  - Continue on error
  - Use fallback value
- **Default**: Stop on error

## Variables Usage

### Input Variables
- Can pass any workflow variable as argument
- `{{variable_name}}`: In arguments
- Supports complex objects

### Output Variables
- `{{function_result}}`: Return value from function
- `{{execution_status}}`: Success or error
- `{{error_message}}`: Error details if failed

## Common Use Cases

### 1. Get Current Time
```
Function: frappe.utils.now
No arguments needed
Returns: Current datetime
```

### 2. Send SMS
```
Function: frappe.core.doctype.sms_settings.sms_settings.send_sms
Arguments: [{{phone_numbers}}]
Kwargs: {"message": "{{sms_text}}"}
```

### 3. Get Document
```
Function: frappe.get_doc
Arguments: ["Customer", "{{customer_id}}"]
Returns: Document object
```

### 4. Run Report
```
Function: frappe.desk.query_report.run
Kwargs: {
  "report_name": "Sales Analytics",
  "filters": {{report_filters}}
}
```

### 5. Clear Cache
```
Function: frappe.clear_cache
Kwargs: {"user": "{{user_email}}"}
Clears user-specific cache
```

## Best Practices

1. **Whitelist Functions**: Ensure functions are whitelisted
2. **Parameter Validation**: Validate arguments before calling
3. **Error Handling**: Implement proper error handling
4. **Security**: Be cautious with user inputs
5. **Performance**: Consider function execution time
6. **Documentation**: Document custom function usage
7. **Testing**: Test with various input scenarios

## Related Nodes
- **Execute Python**: For inline Python code
- **Call API**: For HTTP API calls
- **Variable Filter**: For data preparation
- **Data to Doc**: For document operations

## Technical Notes
- Only whitelisted functions can be called
- Respects function permissions
- Handles return value serialization
- Supports async function calls
- Maintains execution context
- Logs all function calls
- Implements timeout mechanism
- Handles complex return types

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
