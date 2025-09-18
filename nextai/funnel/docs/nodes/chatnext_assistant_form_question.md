<!-- Last Updated: 2025-09-14 11:56:39.588995 -->
# Assistant Form Question

## Overview
The Assistant Form Question node allows you to display interactive forms within ChatNext Assistant conversations. This node can present either pre-built forms or dynamically constructed forms to collect structured information from users. It supports various form fields and validation rules, making it ideal for gathering detailed user input in a conversational interface.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Collect structured data from users through forms
- Present multiple input fields in a single interaction
- Validate user input with specific rules
- Create dynamic forms based on variables or conditions
- Gather complex information that requires different field types (text, dropdowns, checkboxes, etc.)
- Implement multi-step data collection processes

## Configuration Fields

### Dynamic Form Settings
- **Dynamic Form**: Checkbox to enable dynamic form creation
  - When enabled: Create forms using JSON configuration
  - When disabled: Select from pre-built forms

### Variable Form Configuration (appears when Dynamic Form is enabled)
- **Is Variable Form**: Checkbox to use variables for form structure
  - When enabled: Form structure comes from a variable
  - When disabled: Form structure defined directly in configuration

### Form Source Selection
**When Dynamic Form is disabled:**
- **Select Form**: Dropdown to choose from existing Microapp Form Widgets
  - Required field
  - Fetches forms from `/api/resource/Microapp%20Form%20Widget`
  - Displays form label and name

**When Dynamic Form and Variable Form are enabled:**
- **Form Io Variable**: Text field specifying the variable containing form JSON
  - Default value: "formio_json"
  - Contains the variable name that holds the form structure

**When Dynamic Form is enabled but Variable Form is disabled:**
- **Form Io Json**: Textarea for direct JSON form configuration
  - Required field
  - HTML format input
  - Define the complete form structure in JSON format

### Data Configuration
- **Pre-fill data (JSON)**: Textarea for initial form data
  - Optional field
  - JSON format to populate form fields with default values
  - Use variables like `{{variable_name}}` to dynamically populate fields

### Response Handling
- **Answer Variable**: Text field (required)
  - Name of the variable to store user's form submission
  - Stores the complete form response as JSON
  - Description: "Name of variable where the answer (JSON) from user to be stored into"

### Data Management
- **Enable Data Update on Submit**: Checkbox
  - When enabled: Allows updating existing data on form submission
  - When disabled: Creates new data entries only

## Variables Usage
This node supports extensive variable usage:

### Input Variables
- `{{form_structure_variable}}`: For dynamic form JSON structure
- `{{prefill_data_variable}}`: For pre-populating form fields
- `{{conditional_values}}`: For conditional field display

### Output Variables
- The specified Answer Variable will contain the form submission data
- Format: JSON object with field names as keys and user inputs as values

### Example Variable Usage
```json
{
  "user_name": "{{customer_name}}",
  "email": "{{customer_email}}",
  "default_status": "{{current_status}}"
}
```

## Common Use Cases

### 1. Customer Information Collection
```json
{
  "components": [
    {
      "type": "textfield",
      "key": "full_name",
      "label": "Full Name",
      "validate": {"required": true}
    },
    {
      "type": "email",
      "key": "email",
      "label": "Email Address",
      "validate": {"required": true}
    }
  ]
}
```

### 2. Feedback Form
- Collect ratings, comments, and suggestions
- Use dropdowns for categories and text areas for detailed feedback

### 3. Application Forms
- Multi-step application processes
- File uploads for documents
- Conditional fields based on previous answers

### 4. Survey Collection
- Radio buttons for single choice questions
- Checkboxes for multiple selections
- Rating scales for satisfaction surveys

### 5. Dynamic Configuration Forms
- Forms that change based on user type or context
- Conditional field display based on previous selections

## Best Practices

### Form Design
1. **Keep Forms Focused**: Limit forms to essential fields to avoid overwhelming users
2. **Use Clear Labels**: Provide descriptive labels and help text for complex fields
3. **Implement Validation**: Use appropriate validation rules to ensure data quality
4. **Progressive Disclosure**: Use conditional fields to show relevant options only

### Variable Management
1. **Descriptive Variable Names**: Use clear names for answer variables (e.g., "customer_info", "application_data")
2. **Pre-fill Smart Defaults**: Use existing data to reduce user input effort
3. **Validate JSON Structure**: Ensure form JSON is properly formatted before use

### User Experience
1. **Provide Context**: Explain why the form is needed and how data will be used
2. **Show Progress**: For long forms, indicate progress or break into multiple steps
3. **Error Handling**: Provide clear error messages and validation feedback
4. **Mobile Optimization**: Ensure forms work well on different screen sizes

### Data Handling
1. **Secure Sensitive Data**: Be mindful of data privacy and security requirements
2. **Backup Strategies**: Consider enabling data update features for editable forms
3. **Data Validation**: Implement both client-side and server-side validation

## Related Nodes
- **Assistant Text Question**: For simple text input collection
- **Assistant Multi Actions**: For presenting action choices after form submission
- **Assistant Message**: For providing instructions or context before forms
- **Data to Doc**: For saving form responses to documents
- **Trigger Funnel**: For starting other processes based on form data
- **Variable Filter**: For processing form responses before storage
- **Assistant UI Action**: For custom UI interactions with form data

## Technical Notes
- Form structure follows Form.io JSON schema
- Supports all standard HTML5 input types
- Conditional logic available for dynamic field display
- Integrates with Frappe's permission system
- Response data automatically serialized as JSON
- Supports file uploads and media attachments (implementation dependent)

---

**Last Updated:** September 14, 2025 at 11:56:39 AM
