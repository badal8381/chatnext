<!-- Last Updated: 2024-11-29 22:34:04.491957 -->
# Send Notification

## Overview
The Send Notification node sends system notifications to users through various channels including in-app notifications, push notifications, SMS, and system alerts. It provides a unified interface for multi-channel user communication.

## Category and Type
- **Category**: Notification
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Alert users of important events
- Send system notifications
- Deliver push notifications
- Send SMS alerts
- Create in-app notifications
- Broadcast announcements
- Send reminder notifications
- Alert about workflow status

## Configuration Fields

### Notification Type
- **Field Type**: Select dropdown (required)
- **Options**:
  - System (in-app)
  - Push notification
  - SMS
  - All channels
- **Default**: System

### Recipients
- **Field Type**: Multi-select/Text field (required)
- **Description**: User IDs, roles, or phone numbers
- **Format**: Comma-separated list
- **Supports**: Variables like {{user_list}}

### Message Content

#### Title
- **Field Type**: Text field (required)
- **Description**: Notification title/subject
- **Max Length**: 100 characters
- **Supports**: Variables

#### Message
- **Field Type**: Textarea (required)
- **Description**: Notification body
- **Max Length**: 500 characters
- **Supports**: Variables and formatting

#### Priority
- **Field Type**: Select dropdown
- **Options**:
  - High (immediate delivery)
  - Normal (standard delivery)
  - Low (batch delivery)
- **Default**: Normal

### Additional Options

#### Action URL
- **Field Type**: Text field (optional)
- **Description**: Link to open on notification click
- **Format**: Relative or absolute URL

#### Icon
- **Field Type**: Select/Text field
- **Description**: Notification icon
- **Options**: Predefined icons or custom URL

#### Expires After
- **Field Type**: Number field
- **Description**: Hours until notification expires
- **Default**: 24 hours

#### Track Delivery
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Track notification delivery status

## Variables Usage

### Input Variables
- `{{recipient_list}}`: Dynamic recipient list
- `{{notification_data}}`: Data for message formatting
- `{{action_link}}`: Dynamic action URL

### Output Variables
- `{{notification_id}}`: Unique notification ID
- `{{delivery_status}}`: Delivery status per recipient
- `{{delivered_count}}`: Number of successful deliveries

## Common Use Cases

### 1. Order Status Update
```
Type: Push notification
Recipients: {{customer_id}}
Title: Order Status Update
Message: Your order #{{order_id}} is {{status}}
Action URL: /orders/{{order_id}}
```

### 2. System Maintenance Alert
```
Type: All channels
Recipients: all_users
Title: Scheduled Maintenance
Message: System will be unavailable from {{start_time}}
Priority: High
```

### 3. Task Assignment
```
Type: System
Recipients: {{assigned_user}}
Title: New Task Assigned
Message: You've been assigned: {{task_title}}
Action URL: /tasks/{{task_id}}
```

### 4. SMS Alert
```
Type: SMS
Recipients: {{phone_number}}
Message: OTP: {{otp_code}} Valid for 5 minutes
Priority: High
Expires After: 0.083 (5 minutes)
```

### 5. Approval Required
```
Type: Push notification
Recipients: {{approver_list}}
Title: Approval Required
Message: {{document_type}} needs your approval
Action URL: /approvals/pending
Priority: High
```

## Best Practices

1. **Message Clarity**: Keep messages concise and clear
2. **Priority Usage**: Use high priority sparingly
3. **Recipient Validation**: Verify recipient availability
4. **Channel Selection**: Choose appropriate channels
5. **Timing**: Consider timezone and working hours
6. **Personalization**: Use variables for personal touch
7. **Action Links**: Provide relevant action URLs
8. **Tracking**: Monitor delivery for critical notifications

## Related Nodes
- **Send Mail**: For email notifications
- **Send Bulk Mail**: For mass email campaigns
- **WhatsApp Message**: For WhatsApp notifications
- **ChatNext Assistant Message**: For in-app messages

## Technical Notes
- Integrates with notification service providers
- Supports batched delivery for efficiency
- Handles offline device scenarios
- Implements retry mechanisms
- Respects user notification preferences
- Supports rich media in push notifications
- Maintains delivery logs
- Handles rate limiting per channel

---

**Last Updated:** November 29, 2024 at 10:34:04 PM
