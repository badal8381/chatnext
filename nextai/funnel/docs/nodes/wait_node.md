<!-- Last Updated: 2024-12-02 13:58:43.970537 -->
# Wait Node

## Overview
The Wait Node pauses workflow execution for a specified duration. It's useful for implementing delays, rate limiting, scheduling gaps between operations, and giving time for external processes to complete.

## Category and Type
- **Category**: Control Flow
- **Type**: Awaiting Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Add delays between API calls (rate limiting)
- Wait for external processes to complete
- Schedule time gaps in workflows
- Implement retry delays
- Create timed sequences
- Pace message sending
- Allow time for data propagation
- Implement cooling-off periods

## Configuration Fields

### Wait Duration
- **Field Type**: Number field (required)
- **Description**: Duration to wait
- **Unit**: Defined by time unit field

### Time Unit
- **Field Type**: Select dropdown (required)
- **Options**:
  - Seconds
  - Minutes
  - Hours
  - Days
- **Default**: Seconds

### Dynamic Wait
- **Field Type**: Checkbox
- **Description**: Use variable for wait time
- **Default**: false

### Wait Variable
- **Field Type**: Text field
- **Visible When**: Dynamic Wait = true
- **Description**: Variable containing wait duration

## Variables Usage

### Input Variables
- `{{wait_duration}}`: When using dynamic wait
- All variables remain accessible during wait

### Output Variables
- No new variables created
- Workflow context preserved during wait

## Common Use Cases

### 1. API Rate Limiting
```
Wait Duration: 1
Time Unit: Seconds
Purpose: Prevent API rate limit violations
```

### 2. Email Sequence Delay
```
Wait Duration: 24
Time Unit: Hours
Purpose: Space out email campaign messages
```

### 3. Retry Delay
```
Wait Duration: 5
Time Unit: Minutes
Purpose: Wait before retrying failed operation
```

### 4. Business Hours Wait
```
Dynamic Wait: true
Wait Variable: {{hours_until_business_open}}
Purpose: Wait until business hours
```

### 5. Data Processing Gap
```
Wait Duration: 30
Time Unit: Seconds
Purpose: Allow time for database replication
```

## Best Practices

1. **Appropriate Durations**: Use reasonable wait times
2. **Dynamic Waits**: Use variables for flexible delays
3. **Error Handling**: Consider timeout implications
4. **Performance**: Long waits consume resources
5. **User Experience**: Inform users of delays
6. **Testing**: Test with different durations
7. **Documentation**: Document why wait is needed

## Related Nodes
- **Wait Till Date**: For waiting until specific time
- **Wait for Nodes to Complete**: For synchronization
- **Cron Node**: For scheduled execution
- **Stop Current Workflow**: For conditional termination

## Technical Notes
- Workflow remains in "waiting" state
- Resources are released during wait
- Wait is persistent across server restarts
- Maximum wait duration limits apply
- Precision depends on system scheduler
- Can be cancelled during wait
- Maintains exact wait duration

---

**Last Updated:** December 02, 2024 at 01:58:43 PM
