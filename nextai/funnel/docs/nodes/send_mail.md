<!-- Last Updated: 2025-03-17 10:21:08.192406 -->
# Send Mail

## Overview
The Send Mail node enables sending emails through funnel workflows with comprehensive configuration options including templates, attachments, and multi-recipient support. It integrates with Frappe's email system and supports both custom content and pre-defined templates.

## Category and Type
- **Category**: Email
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send notification emails to users
- Deliver automated reports or documents
- Send confirmation emails after form submissions
- Distribute documents with print attachments
- Send template-based communications
- Notify multiple recipients about workflow events
- Send personalized emails with dynamic content

## Configuration Fields

### Email Account Settings
- **Select Email Account**: Dropdown (optional)
  - Choose from configured email accounts
  - Leave blank to use default email account
  - Description: "Keep Blank to use default email account"

### Template Options
- **Select From Email Templates**: Checkbox
  - When enabled: Use pre-defined email templates
  - When disabled: Create custom email content

**When using templates:**
- **Select Email Template**: Dropdown (required when template option enabled)
  - Choose from available Email Template records
  - Automatically populates subject and content
- **Create New Email Template**: Button
  - Opens new Email Template form in separate window

**When not using templates:**
- **Email Subject**: Text field (required)
  - Subject line for the email
  - Supports variable interpolation
- **Email Content**: Markdown editor (required)
  - Rich text email content
  - Supports HTML and markdown formatting

### Recipient Configuration
- **Recipients**: Autocomplete field (required)
  - Comma-separated list of email addresses
  - Supports variable interpolation
  - Description: "Comma (,) seperated list of recepients (when this field is provided above field would be ignored)"

- **Sender User Id**: Autocomplete field (optional)
  - Specify sender user ID
  - Uses default if not specified

- **CC**: Autocomplete field (optional)
  - Carbon copy recipients
  - Comma-separated list
  - Description: "Comma (,) seperated list of recepients to keep in CC"

- **BCC**: Autocomplete field (optional)
  - Blind carbon copy recipients
  - Comma-separated list
  - Description: "Comma (,) seperated list of recepients to keep in BCC"

### Additional Options
- **Send to Assigned Users also**: Checkbox
  - When enabled: Also sends to users assigned to linked documents
  - Default: false

### Document Linking
- **Link Doctype**: Checkbox
  - Enable to link email with specific document

**When Link Doctype is enabled:**
- **Doc Type**: Dropdown (required)
  - Select document type to link with
- **Doc Name**: Text field (required)
  - Name of the document to link with

### Attachments
- **Attach Prints**: Checkbox
  - Enable to attach print formats of documents

**When Attach Prints is enabled:**
- **Attachments**: Edit grid for multiple attachments
  - **Doc Type**: Dropdown (required) - Document type for attachment
  - **Doc Name**: Text field (required) - Document name for attachment
  - **Use Variable for Print Format**: Checkbox
    - When enabled: Use variable for print format name
    - When disabled: Select from dropdown
  - **Variable Print Format**: Text field (when variable option enabled)
    - Default: `{{print}}`
  - **Print Format**: Dropdown (when variable option disabled)
    - Choose specific print format
    - Filters based on selected doctype
    - Description: "Keep empty to use default print format"

### Legacy Fields (deprecated)
- **Recipients (Legacy)**: Data grid (disabled)
  - Description: "This is no more supported use the new seperate field for recepient and CC"
  - Contains Recipient and CC fields
  - Automatically hidden when new recipient field is used

## Variables Usage

### Input Variables
- `{{email_list}}`: Dynamic recipient list
- `{{subject_text}}`: Dynamic subject content
- `{{email_body}}`: Dynamic email content
- `{{document_name}}`: Document reference for linking
- `{{print_format_name}}`: Dynamic print format selection
- `{{sender_email}}`: Sender identification
- `{{cc_list}}`: Carbon copy recipients
- `{{bcc_list}}`: Blind carbon copy recipients

### Example Variable Usage
```
Recipients: {{customer_email}}, {{manager_email}}
Subject: Order Confirmation - {{order_number}}
Content: Dear {{customer_name}}, your order has been {{status}}.
Doc Name: {{order_doc_name}}
```

## Common Use Cases

### 1. Order Confirmation
```
Subject: Order Confirmation - {{order_number}}
Recipients: {{customer_email}}
Template: Order Confirmation Template
Attach Prints: true (Invoice print format)
```

### 2. Approval Notifications
```
Subject: Approval Required - {{document_title}}
Recipients: {{approver_emails}}
CC: {{requestor_email}}
Link Doctype: true
```

### 3. Report Distribution
```
Subject: Weekly Report - {{report_date}}
Recipients: {{management_emails}}
Attachments: Multiple reports with custom print formats
```

### 4. Status Updates
```
Subject: Status Update - {{project_name}}
Recipients: {{stakeholder_emails}}
Template: Status Update Template
```

## Best Practices

### Email Configuration
1. **Use Templates**: Create reusable templates for consistent messaging
2. **Default Account**: Configure a reliable default email account
3. **Error Handling**: Monitor email sending failures
4. **Rate Limits**: Be mindful of email service provider limits

### Recipient Management
1. **Validation**: Validate email addresses before sending
2. **Privacy**: Use BCC for bulk emails to protect recipient privacy
3. **Personalization**: Use variables for personalized content
4. **Opt-out**: Provide unsubscribe options for marketing emails

### Content Creation
1. **Clear Subjects**: Write descriptive, actionable subject lines
2. **Mobile Friendly**: Design content that works on mobile devices
3. **Variable Testing**: Test variable interpolation thoroughly
4. **HTML Formatting**: Use proper HTML structure for rich content

### Attachments
1. **File Size**: Monitor attachment file sizes
2. **Print Formats**: Test print formats before using in production
3. **Variable Formats**: Use variables for dynamic print format selection
4. **Security**: Ensure attached documents don't contain sensitive data

## Related Nodes
- **Send Bulk Mail**: For high-volume email campaigns
- **Reply to Mail**: For responding to incoming emails
- **Email Trigger**: For email-based workflow initiation
- **Create Print File**: For generating attachment documents
- **Data to Doc**: For creating email logs
- **Variable Filter**: For processing email data
- **Assistant Message**: For ChatNext Assistant notifications
- **Send Notification**: For system notifications

## Technical Notes
- Integrates with Frappe's Email Queue for reliable delivery
- Supports HTML and plain text email formats
- Automatically handles email template variable substitution
- Creates email communication records for tracking
- Supports email bounce handling and delivery status
- Respects email account authentication settings
- Handles attachment generation and optimization
- Supports internationalization for multi-language emails
- Implements proper error handling and retry mechanisms
- Logs all email activities for audit purposes

---

**Last Updated:** March 17, 2025 at 10:21:08 AM
