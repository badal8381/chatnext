<!-- Last Updated: 2025-01-23 18:17:23.604697 -->
# Assistant Message

## Overview
The Assistant Message node displays text messages within ChatNext Assistant conversations. This node is used to send informational content, instructions, or responses to users. It supports both plain text and HTML formatting, making it versatile for various communication needs in conversational workflows.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send informational messages to users
- Provide instructions or guidance
- Display dynamic content using variables
- Show formatted text with HTML elements
- Present system responses or notifications
- Give feedback or confirmations
- Display error messages or warnings
- Share status updates or progress information

## Configuration Fields

### Message Content
- **Message**: Textarea (required)
  - The main content to display to the user
  - HTML format input supported
  - Fixed size with 3 rows
  - Supports variable interpolation using `{{variable_name}}`
  - Can contain plain text or HTML markup

### HTML Rendering Options
- **Render as Html**: Checkbox
  - Default: false (renders as plain text)
  - When enabled: Message content is rendered as HTML
  - When disabled: Message content is displayed as plain text
  - **Security Warning**: Shows warning about potential security risks when enabled

### Security Warning Display
- **HTML Warning**: HTML element (conditional)
  - Appears only when "Render as Html" is enabled
  - Displays: "Rendering as Html might be harmful. use this only if necessary."
  - Color: Red text to emphasize the warning
  - Non-persistent, display-only element

## Variables Usage
This node supports extensive variable usage for dynamic content:

### Input Variables
- `{{user_name}}`: Display user's name in messages
- `{{current_time}}`: Show current timestamp
- `{{status}}`: Display process status
- `{{data_value}}`: Show data from previous nodes
- `{{calculation_result}}`: Display computed values

### Example Variable Usage
```
Hello {{user_name}}, your order #{{order_id}} has been {{status}}.
Expected delivery: {{delivery_date}}

Next steps:
- {{next_action}}
- Contact us at {{support_email}}
```

### HTML with Variables
When HTML rendering is enabled:
```html
<h2>Welcome {{user_name}}!</h2>
<p>Your account balance is: <strong>${{balance}}</strong></p>
<ul>
  <li>Last login: {{last_login}}</li>
  <li>Status: <em>{{account_status}}</em></li>
</ul>
```

## Common Use Cases

### 1. Welcome Messages
```
Welcome to our service, {{user_name}}!
We're excited to help you with {{service_type}}.
```

### 2. Status Updates
```
Processing your request...
Current status: {{processing_status}}
Estimated completion: {{eta}}
```

### 3. Error Messages
```
Sorry, we encountered an issue:
{{error_message}}

Please try again or contact support.
```

### 4. Confirmation Messages
```
✅ Success! Your {{action_type}} has been completed.
Reference ID: {{reference_id}}
```

### 5. Instruction Messages
```
Please follow these steps:
1. {{step_1}}
2. {{step_2}}
3. {{step_3}}

Need help? Type "help" or contact {{support_contact}}
```

### 6. Data Display
```html
<div style="background: #f0f0f0; padding: 10px;">
  <h3>Your Information</h3>
  <p><strong>Name:</strong> {{full_name}}</p>
  <p><strong>Email:</strong> {{email}}</p>
  <p><strong>Status:</strong> {{status}}</p>
</div>
```

## Best Practices

### Content Design
1. **Keep Messages Clear**: Use simple, direct language
2. **Be Concise**: Avoid overly long messages that overwhelm users
3. **Use Consistent Tone**: Match your brand voice and style
4. **Include Context**: Provide relevant information for user understanding

### Variable Usage
1. **Validate Variables**: Ensure variables exist before using them
2. **Provide Fallbacks**: Consider default values for missing variables
3. **Format Appropriately**: Format dates, numbers, and text consistently
4. **Escape Special Characters**: Be careful with user-generated content

### HTML Usage
1. **Use Sparingly**: Only enable HTML when necessary for formatting
2. **Sanitize Content**: Ensure HTML content is safe and properly escaped
3. **Test Thoroughly**: Verify HTML renders correctly across different devices
4. **Accessibility**: Use semantic HTML and consider screen readers

### Security Considerations
1. **Avoid User HTML**: Never allow user input to be rendered as HTML directly
2. **Sanitize Variables**: Clean variables that might contain HTML or scripts
3. **Content Security**: Be cautious with dynamic HTML content from external sources
4. **Regular Review**: Periodically review HTML-enabled messages for security

### User Experience
1. **Progressive Information**: Break complex information into multiple messages
2. **Visual Hierarchy**: Use formatting to emphasize important information
3. **Actionable Content**: Include clear next steps when appropriate
4. **Personalization**: Use variables to personalize the experience

## Related Nodes
- **Assistant Text Question**: For collecting user input after messages
- **Assistant Form Question**: For complex data collection following information display
- **Assistant Multi Actions**: For presenting action options after messages
- **Trigger Funnel**: For starting other processes based on message interactions
- **Variable Filter**: For processing data before displaying in messages
- **Assistant UI Action**: For custom UI interactions
- **Send Message WhatsApp**: For similar messaging on WhatsApp platform
- **Send Mail**: For sending similar content via email

## Technical Notes
- Message content supports HTML formatting when enabled
- Variables are interpolated at runtime
- HTML content should be properly formed and validated
- Security warnings appear automatically when HTML rendering is enabled
- No output variables are created by this node
- Content is delivered through the ChatNext Assistant interface
- Supports emoji and special characters in text mode
- HTML mode requires careful handling of user-generated content

---

**Last Updated:** January 23, 2025 at 06:17:23 PM
