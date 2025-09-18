<!-- Last Updated: 2024-08-30 20:32:52.433174 -->
# Cron Trigger

## Overview
The Cron Trigger node initiates workflows on a schedule using cron expressions. It enables recurring automated tasks, scheduled reports, periodic data synchronization, and time-based workflow execution.

## Category and Type
- **Category**: Trigger
- **Type**: Trigger
- **Element Type**: Trigger

## When to Use It
Use this node when you need to:
- Run workflows on schedule
- Generate periodic reports
- Perform regular data backups
- Send scheduled notifications
- Sync data at intervals
- Clean up old records
- Monitor system health
- Execute maintenance tasks

## Configuration Fields

### Cron Expression
- **Field Type**: Text field (required)
- **Description**: Cron schedule expression
- **Format**: Standard cron syntax
- **Examples**:
  - `0 9 * * *` (Daily at 9 AM)
  - `0 */2 * * *` (Every 2 hours)
  - `0 0 * * 1` (Weekly on Monday)
  - `0 0 1 * *` (Monthly on 1st)

### Timezone
- **Field Type**: Select dropdown
- **Default**: System timezone
- **Description**: Timezone for schedule execution

### Enable/Disable
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Toggle schedule activation

### Start Date
- **Field Type**: Date field (optional)
- **Description**: Date to start schedule

### End Date
- **Field Type**: Date field (optional)
- **Description**: Date to stop schedule

### Max Runs
- **Field Type**: Number field (optional)
- **Description**: Maximum number of executions

### Description
- **Field Type**: Textarea
- **Description**: Purpose of scheduled workflow

## Variables Usage

### Output Variables
- `{{trigger_time}}`: Execution timestamp
- `{{previous_run}}`: Last execution time
- `{{next_run}}`: Next scheduled execution
- `{{run_count}}`: Number of executions

## Common Use Cases

### 1. Daily Report Generation
```
Cron Expression: 0 6 * * *
Description: Generate daily sales report at 6 AM
Timezone: America/New_York
```

### 2. Hourly Data Sync
```
Cron Expression: 0 * * * *
Description: Sync data every hour
Max Runs: 24 (one day limit)
```

### 3. Weekly Backup
```
Cron Expression: 0 2 * * 0
Description: Weekly backup every Sunday at 2 AM
```

### 4. Monthly Invoice Generation
```
Cron Expression: 0 0 1 * *
Description: Generate invoices on 1st of month
```

### 5. Business Hours Check
```
Cron Expression: */15 9-17 * * 1-5
Description: Every 15 mins during business hours
```

## Cron Expression Guide

### Format
```
* * * * *
│ │ │ │ │
│ │ │ │ └─ Day of week (0-7, Sun=0 or 7)
│ │ │ └─── Month (1-12)
│ │ └───── Day of month (1-31)
│ └─────── Hour (0-23)
└───────── Minute (0-59)
```

### Special Characters
- `*` : Any value
- `,` : Value list (e.g., 1,3,5)
- `-` : Range (e.g., 1-5)
- `/` : Step values (e.g., */5)

## Best Practices

1. **Time Zones**: Consider timezone for international operations
2. **Overlap Prevention**: Avoid overlapping executions
3. **Error Handling**: Handle missed executions
4. **Resource Planning**: Consider system load
5. **Monitoring**: Track execution success
6. **Documentation**: Document schedule purpose
7. **Testing**: Test cron expressions before deployment

## Related Nodes
- **Wait Till Date**: For one-time scheduled execution
- **Manual Trigger**: For on-demand execution
- **Document Event Trigger**: For event-based triggers
- **Email Trigger**: For email-based triggers

## Technical Notes
- Uses system cron scheduler
- Persists across server restarts
- Handles daylight saving time
- Logs all executions
- Supports seconds precision (extended cron)
- Can catch up missed executions
- Respects system maintenance windows

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
