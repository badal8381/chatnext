<!-- Last Updated: 2024-08-30 20:32:52.289070 -->
# Send WhatsApp Template

## Overview
The Send WhatsApp Template node sends pre-approved WhatsApp template messages. These templates must be approved by WhatsApp Business API and support variable substitution for personalized messaging while maintaining compliance.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send business-initiated conversations
- Send notifications outside 24-hour window
- Send standardized messages
- Deliver transactional updates
- Send appointment reminders
- Provide order confirmations
- Send OTP messages
- Deliver account alerts

## Configuration Fields

### Template Selection
- **Field Type**: Select dropdown (required)
- **Description**: Pre-approved template name
- **Source**: WhatsApp Business API templates

### Recipient
- **Field Type**: Text field (required)
- **Description**: WhatsApp number with country code
- **Format**: +1234567890
- **Supports**: Variables

### Template Variables
- **Field Type**: Key-value pairs
- **Description**: Variables for template placeholders
- **Format**: variable_name: value

### Language
- **Field Type**: Select dropdown
- **Description**: Template language version
- **Default**: Account default language

## Variables Usage

### Input Variables
- `{{recipient_number}}`: Recipient WhatsApp number
- `{{template_vars}}`: Dynamic template variables
- Template-specific variables for placeholders

### Output Variables
- `{{message_id}}`: WhatsApp message ID
- `{{delivery_status}}`: Message delivery status
- `{{template_used}}`: Template name used

## Common Use Cases

### 1. Order Confirmation
```
Template: order_confirmation
Variables:
  customer_name: {{name}}
  order_number: {{order_id}}
  delivery_date: {{expected_date}}
```

### 2. Appointment Reminder
```
Template: appointment_reminder
Variables:
  patient_name: {{patient}}
  appointment_time: {{time}}
  doctor_name: {{doctor}}
```

### 3. OTP Verification
```
Template: otp_message
Variables:
  otp_code: {{generated_otp}}
  validity: 5 minutes
```

### 4. Shipping Update
```
Template: shipping_notification
Variables:
  tracking_number: {{tracking_id}}
  carrier: {{shipping_company}}
  delivery_url: {{tracking_link}}
```

## Best Practices

1. **Template Approval**: Ensure templates are approved
2. **Variable Validation**: Verify all variables are provided
3. **Language Matching**: Use recipient's preferred language
4. **Compliance**: Follow WhatsApp Business policies
5. **Testing**: Test templates before production use
6. **Fallback**: Have fallback for template failures

## Technical Notes
- Requires WhatsApp Business API setup
- Templates must be pre-approved by Meta
- Supports rich media templates
- Handles multiple language versions
- Tracks message delivery status
- Implements retry mechanisms

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
