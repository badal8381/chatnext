<!-- Last Updated: 2024-08-30 20:32:50.905130 -->
# Wait Till Date

## Overview
The Wait Till Date node pauses workflow execution until a specific date and time. It enables scheduled workflow resumption, deadline-based processing, and time-sensitive automation.

## Category and Type
- **Category**: Control Flow
- **Type**: Awaiting Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Schedule workflow resumption
- Wait for specific dates/times
- Implement deadline logic
- Create scheduled reminders
- Delay until business hours
- Wait for month/year end
- Schedule batch processing
- Implement time-based triggers

## Configuration Fields

### Target Date/Time
- **Field Type**: DateTime field (required)
- **Description**: Date and time to wait until
- **Format**: YYYY-MM-DD HH:MM:SS
- **Supports**: Variables like {{deadline_date}}

### Dynamic Date
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Calculate date dynamically

### Date Calculation
- **Field Type**: Text field
- **Visible When**: Dynamic Date = true
- **Description**: Expression to calculate date
- **Example**: {{today}} + 7 days

### Timezone
- **Field Type**: Select dropdown
- **Default**: System timezone
- **Description**: Timezone for date/time

## Variables Usage

### Input Variables
- `{{target_date}}`: Specific date to wait until
- `{{calculated_date}}`: Dynamically calculated date

### Output Variables
- `{{actual_resume_time}}`: When workflow actually resumed
- `{{wait_duration}}`: Total time waited

## Common Use Cases

### 1. Scheduled Report
```
Wait Until: {{first_day_next_month}}
Purpose: Generate monthly report
```

### 2. Reminder System
```
Wait Until: {{appointment_date}} - 1 day
Purpose: Send appointment reminder
```

### 3. Business Hours Processing
```
Wait Until: {{next_business_day}} 09:00:00
Purpose: Process during business hours
```

### 4. Deadline Enforcement
```
Wait Until: {{task_deadline}}
Purpose: Trigger escalation if not complete
```

### 5. Scheduled Campaign
```
Wait Until: {{campaign_launch_date}}
Purpose: Start marketing campaign
```

## Best Practices

1. **Timezone Awareness**: Consider timezone differences
2. **Past Dates**: Handle dates already passed
3. **Long Waits**: Consider resource implications
4. **Cancellation**: Allow workflow cancellation during wait
5. **Precision**: Account for execution time variance
6. **Documentation**: Document wait purpose
7. **Testing**: Test with various date scenarios

## Related Nodes
- **Wait Node**: For duration-based waits
- **Cron Node**: For recurring schedules
- **Stop Current Workflow**: For cancellation

## Technical Notes
- Persists across server restarts
- Handles daylight saving changes
- Supports millisecond precision
- Releases resources during wait
- Can be cancelled while waiting
- Logs wait start and end times

---

**Last Updated:** August 30, 2024 at 08:32:50 PM
