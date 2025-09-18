<!-- Last Updated: 2024-08-30 20:32:50.649616 -->
# Wait for Nodes to Complete

## Overview
The Wait for Nodes to Complete node synchronizes parallel workflow branches by waiting for specific nodes or branches to complete before continuing. It enables coordination between parallel executions and ensures proper sequencing of dependent operations.

## Category and Type
- **Category**: Control Flow
- **Type**: Awaiting Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Synchronize parallel workflow branches
- Wait for multiple operations to complete
- Aggregate results from parallel tasks
- Ensure prerequisites are met
- Coordinate batch processing
- Implement fork-join patterns
- Wait for async operations
- Control workflow dependencies

## Configuration Fields

### Nodes to Wait For
- **Field Type**: Multi-select/List (required)
- **Description**: Node IDs or branch names to wait for
- **Format**: Comma-separated list

### Wait Mode
- **Field Type**: Select dropdown
- **Options**:
  - All (wait for all nodes)
  - Any (continue when any completes)
  - Minimum count
- **Default**: All

### Minimum Count
- **Field Type**: Number field
- **Visible When**: Wait Mode = "Minimum count"
- **Description**: Minimum nodes that must complete

### Timeout
- **Field Type**: Number field
- **Default**: No timeout
- **Description**: Maximum wait time (minutes)

### Include Failed Nodes
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Count failed nodes as completed

## Variables Usage

### Input Variables
- `{{node_list}}`: Dynamic list of nodes to wait for
- `{{branch_ids}}`: Parallel branch identifiers

### Output Variables
- `{{completed_nodes}}`: List of completed node IDs
- `{{failed_nodes}}`: List of failed node IDs
- `{{completion_count}}`: Number of completed nodes
- `{{aggregated_results}}`: Combined results from all nodes

## Common Use Cases

### 1. Parallel Data Processing
```
Wait for: data_processor_1, data_processor_2, data_processor_3
Wait Mode: All
Aggregate results after all complete
```

### 2. Multi-Channel Notifications
```
Wait for: email_sender, sms_sender, push_sender
Wait Mode: Any
Continue when first notification delivered
```

### 3. Batch Import
```
Wait for: All import_batch_* nodes
Include Failed: false
Process successful imports only
```

### 4. Approval Collection
```
Wait for: manager_approval, finance_approval
Wait Mode: All
Proceed only with all approvals
```

### 5. Resource Preparation
```
Wait for: file_download, database_setup, cache_warm
Timeout: 10 minutes
Ensure resources ready before proceeding
```

## Best Practices

1. **Clear Dependencies**: Define clear node dependencies
2. **Timeout Setting**: Set reasonable timeouts
3. **Error Handling**: Plan for partial completions
4. **Resource Management**: Consider resource usage
5. **Deadlock Prevention**: Avoid circular dependencies
6. **Testing**: Test with various completion scenarios
7. **Documentation**: Document why synchronization is needed

## Related Nodes
- **Split Array**: For creating parallel branches
- **Wait Node**: For time-based waits
- **Stop Current Workflow**: For early termination
- **Trigger Funnel**: For parallel workflow execution

## Technical Notes
- Monitors workflow execution state
- Handles node failure scenarios
- Preserves branch isolation
- Aggregates variables from branches
- Implements deadlock detection
- Supports nested parallelism
- Maintains execution order
- Logs synchronization points

---

**Last Updated:** August 30, 2024 at 08:32:50 PM
