<!-- Last Updated: 2025-01-27 22:05:04.530324 -->
# Email Trigger

## Overview
The Email Trigger node initiates workflows when emails are received. It monitors email accounts for incoming messages and triggers workflows based on sender, subject, content, or other email attributes, enabling email-driven automation.

## Category and Type
- **Category**: Email
- **Type**: Trigger
- **Element Type**: Trigger

## When to Use It
Use this node when you need to:
- Process incoming support emails
- Handle email-based requests
- Extract data from email notifications
- Automate email responses
- Parse email attachments
- Route emails to workflows
- Create tickets from emails
- Monitor specific email patterns

## Configuration Fields

### Email Account
- **Field Type**: Select dropdown (required)
- **Description**: Email account to monitor
- **Source**: Configured email accounts in system

### Trigger Conditions

#### Filter by Sender
- **Field Type**: Text field
- **Description**: Email address or domain to filter
- **Supports**: Wildcards (*@domain.com)

#### Filter by Subject
- **Field Type**: Text field
- **Description**: Subject line pattern to match
- **Supports**: Regular expressions

#### Filter by Content
- **Field Type**: Textarea
- **Description**: Keywords or patterns in email body
- **Supports**: Multiple keywords (comma-separated)

#### Has Attachments
- **Field Type**: Checkbox
- **Description**: Only trigger if email has attachments

### Processing Options

#### Mark as Read
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Mark email as read after processing

#### Move to Folder
- **Field Type**: Text field
- **Description**: Folder to move email after processing

#### Delete After Processing
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Delete email after workflow execution

## Variables Usage

### Output Variables
- `{{email_from}}`: Sender email address
- `{{email_to}}`: Recipient addresses
- `{{email_subject}}`: Email subject line
- `{{email_body}}`: Email body content (plain text)
- `{{email_html}}`: HTML content if available
- `{{email_attachments}}`: List of attachment details
- `{{email_date}}`: Email received date
- `{{email_message_id}}`: Unique message identifier
- `{{email_headers}}`: Email headers dictionary

## Common Use Cases

### 1. Support Ticket Creation
```
Filter by: support@company.com recipient
Action: Create support ticket from email
Mark as Read: true
Move to Folder: Processed
```

### 2. Invoice Processing
```
Filter by Subject: "Invoice"
Has Attachments: true
Action: Extract and process PDF invoices
```

### 3. Order Confirmation Handler
```
Filter by Sender: orders@supplier.com
Filter by Subject: "Order Confirmation"
Action: Update order status in system
```

### 4. Newsletter Subscriber
```
Filter by Subject: "Subscribe"
Action: Add sender to mailing list
Delete After Processing: true
```

### 5. Automated Responses
```
Filter by Content: "information request"
Action: Send automated information packet
Mark as Read: true
```

## Best Practices

1. **Specific Filters**: Use specific filters to avoid false triggers
2. **Email Account**: Use dedicated email accounts for automation
3. **Error Handling**: Handle malformed emails gracefully
4. **Attachment Security**: Scan attachments for security
5. **Rate Limiting**: Implement processing limits
6. **Duplicate Detection**: Check for duplicate processing
7. **Logging**: Log all processed emails
8. **Testing**: Test with various email formats

## Related Nodes
- **Reply to Mail**: To send email responses
- **On Email Reply**: To wait for replies
- **On Email Seen**: To track email opens
- **Send Mail**: To send emails
- **Send Bulk Mail**: For mass email operations

## Technical Notes
- Uses IMAP/POP3 protocols
- Supports OAuth authentication
- Handles various email encodings
- Processes multipart messages
- Maintains email session state
- Supports SSL/TLS connections
- Implements retry mechanisms
- Preserves email metadata

---

**Last Updated:** January 27, 2025 at 10:05:04 PM
