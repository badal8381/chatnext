<!-- Last Updated: 2024-08-30 20:32:52.132835 -->
# Trigger Funnel

## Overview
The Trigger Funnel node starts another funnel workflow from within the current workflow. It enables workflow composition, reusable components, and modular workflow design.

## Category and Type
- **Category**: Funnel
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Select Funnel
- **Field Type**: Select dropdown (required)
- **Description**: Choose the funnel workflow to trigger

### Pass Variables
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Pass current workflow variables to triggered funnel

### Variables to Pass
- **Field Type**: JSON field
- **Visible When**: Pass Variables = true
- **Description**: Specific variables to pass (JSON format)

### Wait for Completion
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Wait for triggered funnel to complete

### Return Variables
- **Field Type**: Text field
- **Visible When**: Wait for Completion = true
- **Description**: Variables to return from triggered funnel

## Common Use Cases
- Reusable workflow components
- Conditional workflow branching
- Parallel workflow execution
- Modular workflow design
- Sub-process handling

## Best Practices
1. **Clear Configuration**: Set up node parameters clearly
2. **Error Handling**: Implement proper error handling
3. **Testing**: Test all workflow paths
4. **Documentation**: Document complex configurations
5. **Performance**: Consider performance implications

## Related Nodes
See other nodes in the same category for related functionality.

## Technical Notes
- Integrates with system APIs
- Handles asynchronous operations
- Maintains workflow state
- Supports error recovery
- Implements retry mechanisms

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
