<!-- Last Updated: 2025-09-18 22:24:21.515649 -->
# Send WhatsApp Template

## Overview
The Send WhatsApp Template node sends pre-approved WhatsApp template messages with support for file attachments. These templates must be approved by WhatsApp Business API and support variable substitution for personalized messaging while maintaining compliance. The node now supports sending media files (images, videos, audio, documents) alongside template messages.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send business-initiated conversations
- Send notifications outside 24-hour window
- Send standardized messages with or without attachments
- Deliver transactional updates
- Send appointment reminders
- Provide order confirmations with documents
- Send OTP messages
- Deliver account alerts with media

## Configuration Fields

### WhatsApp Number
- **Field Type**: Text field (required)
- **Field Key**: `whatsapp_id`
- **Description**: Variable containing valid WhatsApp number
- **Format**: Phone number with or without country code
- **Validation**: Numeric only, 10-12 digits
- **Example**: `{{contact_phone}}` or `919876543210`

### Select WhatsApp Template
- **Field Type**: Select dropdown (required)
- **Field Key**: `whatsapp_template`
- **Description**: Pre-approved WhatsApp template to use
- **Source**: WhatsApp Business API templates

### Template Preview
- **Field Type**: Textarea (optional)
- **Field Key**: `template_text`
- **Description**: Preview of the selected template
- **Purpose**: Display-only field for template content

### File Attachment
- **Field Type**: Text field (optional)
- **Field Key**: `attachment_file`
- **Description**: Add only if required, LEAVE EMPTY if not required
- **Accepts**: File ID from Frappe or file path
- **Supports**: Variables with {{}} syntax
- **Example**: `{{file_id}}` or `/files/document.pdf`
- **Media Types Supported**:
  - Images: jpg, jpeg, png, gif, webp
  - Videos: mp4, avi, mov, wmv, flv, mkv
  - Audio: mp3, wav, ogg, m4a, aac
  - Documents: All other file types

### Template Parameters
- **Field Type**: Data grid (optional)
- **Field Key**: `whatsapp_template_parameters`
- **Description**: Parameters to fill template placeholders
- **Format**: Array of parameter objects
- **Supports**: Variables with {{}} syntax
- **Example**: `[{"parameter": "{{customer_name}}"}, {"parameter": "{{order_id}}"}]`

## Variables Usage

### Input Variables
- `{{whatsapp_id}}`: Recipient WhatsApp number (via whatsapp_id field)
- `{{attachment_file}}`: Optional file ID or path for attachment
- Template parameter variables used in `whatsapp_template_parameters`
- Any variables used for dynamic field values

### Output Variables
- `{{sent_templated_message}}`: Complete message object with all details
- `{{contact_name}}`: Frappe contact name for the WhatsApp number

## Common Use Cases

### 1. Order Confirmation with Invoice
```
Template: order_confirmation
Attachment: {{invoice_file_id}}
Parameters:
  - {{customer_name}}
  - {{order_number}}
  - {{delivery_date}}
```

### 2. Appointment Reminder
```
Template: appointment_reminder
Parameters:
  - {{patient_name}}
  - {{appointment_time}}
  - {{doctor_name}}
```

### 3. Document Delivery
```
Template: document_delivery
Attachment: /files/report.pdf
Parameters:
  - {{recipient_name}}
  - {{document_type}}
```

### 4. Product Catalog with Image
```
Template: product_showcase
Attachment: {{product_image_url}}
Parameters:
  - {{product_name}}
  - {{price}}
  - {{availability}}
```

## Best Practices

1. **Template Approval**: Ensure templates are approved by WhatsApp
2. **Variable Validation**: Verify all required parameters are provided
3. **Phone Number Format**: Accepts 10-12 digit numbers (with or without country code)
4. **File Attachments**: Leave attachment field empty if not needed
5. **Media Type Detection**: File type is automatically detected based on extension
6. **Error Handling**: Validates phone numbers before sending
7. **Compliance**: Follow WhatsApp Business policies

## Technical Notes
- Requires WhatsApp Business API setup
- Templates must be pre-approved by Meta
- Supports rich media templates with attachments
- Automatically detects media type from file extension
- Handles both Frappe file IDs and direct file paths
- Phone validation: Numeric only, 10-12 digits
- Auto-adds country code (91) for 10-digit numbers
- Creates or retrieves WhatsApp contact automatically
- Returns complete message object and contact name

---

**Last Updated:** September 18, 2025 at 10:24:21 PM
