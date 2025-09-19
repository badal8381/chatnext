<!-- Last Updated: 2024-08-30 20:32:51.584678 -->
# Send Bulk Email

## Overview
The Send Bulk Email node sends emails to multiple recipients efficiently. It supports email templates, personalization, batch sending, and delivery tracking, making it ideal for newsletters, announcements, and mass communication campaigns.

## Category and Type
- **Category**: Email
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Send newsletters to subscribers
- Deliver mass announcements
- Send marketing campaigns
- Distribute reports to multiple users
- Send event invitations
- Deliver system-wide notifications
- Process email lists
- Send personalized bulk messages

## Configuration Fields

### Recipients Configuration

#### Recipient List
- **Field Type**: Textarea/List (required)
- **Description**: List of email addresses
- **Format**: Comma-separated or one per line
- **Supports**: Variables like {{email_list}}

#### Recipient Source
- **Field Type**: Select dropdown
- **Options**:
  - Direct list
  - Database query
  - CSV file
  - Variable
- **Default**: Direct list

### Email Content

#### Email Template
- **Field Type**: Select dropdown
- **Description**: Pre-defined email template
- **Optional**: Can use custom content instead

#### Subject
- **Field Type**: Text field (required)
- **Description**: Email subject line
- **Supports**: Personalization variables

#### Body
- **Field Type**: Rich text editor (required)
- **Description**: Email body content
- **Format**: HTML or plain text
- **Supports**: Variables and merge tags

### Sending Options

#### Batch Size
- **Field Type**: Number field
- **Default**: 50
- **Description**: Emails per batch

#### Delay Between Batches
- **Field Type**: Number field
- **Default**: 5 seconds
- **Description**: Pause between batches

#### Personalization
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Enable merge tags for personalization

#### Track Opens
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Track email opens

## Variables Usage

### Input Variables
- `{{recipient_list}}`: List of recipients
- `{{email_data}}`: Data for personalization
- `{{template_variables}}`: Template merge data

### Output Variables
- `{{sent_count}}`: Number of emails sent
- `{{failed_list}}`: Failed email addresses
- `{{delivery_report}}`: Detailed delivery status
- `{{batch_status}}`: Status per batch

## Common Use Cases

### 1. Newsletter Distribution
```
Recipients: {{subscriber_list}}
Template: Monthly Newsletter
Personalization: true
Track Opens: true
```

### 2. Event Invitation
```
Recipients: Database query (event invitees)
Subject: "You're invited to {{event_name}}"
Batch Size: 100
Include RSVP link
```

### 3. System Announcement
```
Recipients: All users
Subject: "Important System Update"
Priority: High
No batching for urgent messages
```

### 4. Marketing Campaign
```
Recipients: Segmented customer list
Template: Product Launch
Personalization: true
Track engagement metrics
```

### 5. Report Distribution
```
Recipients: {{manager_emails}}
Subject: "Weekly Report - {{week_number}}"
Attachments: Generated reports
Batch Size: 25
```

## Best Practices

1. **List Hygiene**: Clean email lists regularly
2. **Personalization**: Use merge tags for relevance
3. **Batching**: Use appropriate batch sizes
4. **Compliance**: Follow anti-spam regulations
5. **Unsubscribe**: Include unsubscribe options
6. **Testing**: Test with small groups first
7. **Monitoring**: Track delivery and bounce rates
8. **Rate Limiting**: Respect provider limits

## Related Nodes
- **Send Mail**: For individual emails
- **Email Trigger**: For email responses
- **Variable Filter**: For list processing
- **Data to Doc**: For logging campaigns

## Technical Notes
- Implements email queue management
- Handles bounce processing
- Supports SPF/DKIM authentication
- Manages unsubscribe lists
- Tracks delivery metrics
- Implements retry mechanisms
- Supports multiple email providers
- Handles rate limiting automatically

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
