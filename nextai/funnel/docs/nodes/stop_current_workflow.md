<!-- Last Updated: 2024-08-30 20:32:51.749078 -->
# Stop Current Workflow

## Overview
The Stop Current Workflow node terminates the current workflow execution. It can be used conditionally to exit workflows based on specific criteria, preventing further processing and resource consumption.

## Category and Type
- **Category**: Control Flow
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Exit workflow on error conditions
- Stop processing based on validation
- Terminate on specific business rules
- Cancel workflow on user request
- Prevent further execution after success
- Implement circuit breaker patterns
- Stop on quota limits
- Exit after achieving goal

## Configuration Fields

### Stop Reason
- **Field Type**: Text field (optional)
- **Description**: Reason for stopping workflow
- **Logged**: Stored in workflow history

### Stop Status
- **Field Type**: Select dropdown
- **Options**:
  - Completed (successful termination)
  - Cancelled (user cancellation)
  - Failed (error termination)
- **Default**: Completed

### Conditional Stop
- **Field Type**: Checkbox
- **Description**: Stop based on condition
- **Default**: false

### Stop Condition
- **Field Type**: Text field
- **Visible When**: Conditional Stop = true
- **Description**: JavaScript expression to evaluate

### Final Message
- **Field Type**: Textarea
- **Description**: Message to log on stop
- **Supports**: Variables

## Variables Usage

### Input Variables
- All workflow variables accessible for conditions
- Can reference any workflow state

### Output Variables
- No new variables (workflow ends)
- Final state preserved in logs

## Common Use Cases

### 1. Validation Failure
```
Stop Reason: "Invalid input data"
Stop Status: Failed
Condition: {{validation_result}} === false
```

### 2. Success Termination
```
Stop Reason: "Process completed successfully"
Stop Status: Completed
Final Message: "Order {{order_id}} processed"
```

### 3. Quota Exceeded
```
Stop Reason: "Daily limit reached"
Stop Status: Cancelled
Condition: {{daily_count}} >= {{max_limit}}
```

### 4. User Cancellation
```
Stop Reason: "Cancelled by user request"
Stop Status: Cancelled
Condition: {{user_action}} === "cancel"
```

### 5. Error Circuit Breaker
```
Stop Reason: "Too many errors"
Stop Status: Failed
Condition: {{error_count}} > 5
```

## Best Practices

1. **Clear Reasons**: Provide descriptive stop reasons
2. **Appropriate Status**: Use correct status for termination type
3. **Logging**: Include relevant data in final message
4. **Conditional Logic**: Test conditions thoroughly
5. **Cleanup**: Ensure resources are released
6. **User Feedback**: Inform users of termination
7. **Error Handling**: Distinguish between error and normal stops

## Related Nodes
- **Wait Node**: For pausing execution
- **Variable Filter**: For condition evaluation
- **Trigger Funnel**: For starting alternative workflows
- **Send Notification**: For stop notifications

## Technical Notes
- Immediately terminates workflow execution
- Preserves workflow state up to stop point
- Triggers workflow completion handlers
- Releases all held resources
- Logs termination in workflow history
- Can trigger cleanup operations
- Supports graceful shutdown

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
