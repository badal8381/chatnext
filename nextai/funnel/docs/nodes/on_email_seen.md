<!-- Last Updated: 2024-08-30 20:32:51.608612 -->
# On Email Seen

## Overview
The On Email Seen node triggers when an email is marked as seen or read. It enables tracking of email engagement, allowing workflows to respond when recipients open emails, useful for follow-ups and engagement analytics.

## Category and Type
- **Category**: Email
- **Type**: Awaiting Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Track email open rates
- Trigger follow-ups on email opens
- Monitor engagement metrics
- Send notifications when emails are read
- Update CRM records on email views
- Implement read receipts
- Analyze email campaign effectiveness
- Trigger sales actions on email engagement

## Configuration Fields

### Email Tracking

#### Email to Track
- **Field Type**: Text field (required)
- **Description**: Email message ID to monitor
- **Source**: From Send Mail node

#### Tracking Method
- **Field Type**: Select dropdown
- **Options**:
  - Pixel tracking
  - Read receipt
  - Mail client API
- **Default**: Pixel tracking

### Timeout Settings

#### Wait Timeout
- **Field Type**: Number field
- **Default**: 72 hours
- **Description**: Maximum time to wait for email open

#### Timeout Action
- **Field Type**: Select dropdown
- **Options**:
  - Continue anyway
  - Stop workflow
  - Trigger alternative action
- **Default**: Continue anyway

### Tracking Options

#### Track Multiple Opens
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Trigger on each open vs first open only

#### Track Location
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Capture geographic location if available

## Variables Usage

### Input Variables
- `{{email_id}}`: Email to track
- `{{recipient_email}}`: Expected recipient

### Output Variables
- `{{email_opened}}`: Boolean - whether opened
- `{{open_timestamp}}`: When email was opened
- `{{open_count}}`: Number of times opened
- `{{device_info}}`: Device/client information
- `{{location}}`: Geographic location if available

## Common Use Cases

### 1. Sales Follow-up
```
Track: Quote email
When opened: Wait 2 hours
Then: Send follow-up call reminder
```

### 2. Marketing Analytics
```
Track: Campaign email
Capture: Open time, device, location
Update: Campaign metrics database
```

### 3. Document Confirmation
```
Track: Contract email
When opened: Log in CRM
Notify: Sales team of engagement
```

### 4. Support Verification
```
Track: Solution email
If not opened in 24 hours: Send SMS
Update: Ticket status
```

### 5. Newsletter Engagement
```
Track: Newsletter
Multiple opens: true
Segment: Engaged subscribers list
```

## Best Practices

1. **Privacy Compliance**: Follow email tracking regulations
2. **Transparent Tracking**: Inform recipients about tracking
3. **Fallback Plans**: Handle cases where tracking fails
4. **Client Compatibility**: Consider email clients that block tracking
5. **Performance**: Don't overload with tracking pixels
6. **Analytics**: Aggregate tracking data for insights
7. **Testing**: Test with various email clients

## Related Nodes
- **Send Mail**: To send tracked emails
- **Reply to Mail**: For follow-up responses
- **On Email Reply**: To track replies
- **Send Notification**: For engagement alerts

## Technical Notes
- Uses tracking pixels for open detection
- Some clients block tracking by default
- Read receipts require recipient consent
- Tracks user agent and IP information
- Handles multiple email clients
- Preserves user privacy settings
- Implements GDPR compliance
- Logs all tracking events

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
