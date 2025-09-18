# Funnel Developer Guide

## Creating Custom Nodes

### Custom Node Structure

Custom nodes allow extending Funnel with specific business logic. Here's how to create one:

#### 1. Create the Node Definition

Add entry to `funnel_node.json`:

```json
{
    "name": "my_custom_node",
    "is_custom": 1,
    "python_function_dotted_path": "myapp.module.my_custom_node",
    "formio_json": {
        "components": [
            {
                "key": "api_key",
                "label": "API Key",
                "type": "textfield",
                "required": true
            }
        ]
    }
}
```

#### 2. Implement the Python Function

```python
# myapp/module.py

def my_custom_node(action_node, variables):
    """
    Custom node implementation

    Args:
        action_node: Node configuration object
        variables: Workflow variables dict

    Returns:
        dict: Result dictionary with standard keys
    """
    import json
    from nextai.funnel.doctype.funnel_task.utils.format_with_variables import format_with_variables

    # Get node configuration
    node_data = json.loads(action_node.data)

    # Get configuration with variable substitution
    api_key = format_with_variables(node_data.get("api_key"), variables)

    # Your custom logic here
    result = perform_custom_operation(api_key)

    # Return standard format
    return {
        "result": result,  # Will be stored in variables if output path configured
        "source_handle_id": None,  # Optional: specific output handle
        "skip_task_creation": False,  # Skip creating next tasks
        "task_info": {}  # Additional info to pass to next tasks
    }
```

### Custom Trigger Implementation

#### 1. Create Trigger Function

```python
# myapp/triggers/my_trigger.py

import frappe
from nextai.funnel.doctype.funnel_task.funnel_task import (
    create_new_task,
    queue_execute_pending_tasks,
    set_funnel_user
)
from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
    get_action_nodes_from_trigger
)

@frappe.whitelist()
def my_custom_trigger(trigger_name, **kwargs):
    """Custom trigger implementation"""

    # Get trigger configuration
    trigger_doc = frappe.get_doc("Funnel Definition", trigger_name)

    # Get connected action nodes
    actions = get_action_nodes_from_trigger(trigger_doc.id)

    # Get published funnel
    published_funnel = frappe.get_doc("Funnel Published", trigger_doc.parent)

    # Set funnel user for execution
    set_funnel_user()

    # Prepare variables
    variables = {
        "event": "my_custom_trigger",
        "trigger_user_id": frappe.session.user,
        **kwargs
    }

    # Create workflow
    workflow = frappe.get_doc({
        "doctype": "Funnel Workflow",
        "funnel": trigger_doc.parent,
        "variables": json.dumps(variables, default=str),
        "priority": 1
    })
    workflow.insert(ignore_permissions=True)

    # Create initial tasks
    for action_node in actions:
        create_new_task(
            workflow.name,
            action_node.id,
            trigger_doc.id,
            "",
            task_info={"trigger": "my_custom"}
        )

    # Queue execution
    queue_execute_pending_tasks()

    return workflow
```

#### 2. Register Trigger Hook

```python
# In your app's hooks.py

doc_events = {
    "Your DocType": {
        "after_insert": "myapp.triggers.my_trigger.on_doc_event"
    }
}

# Or for scheduled triggers
scheduler_events = {
    "cron": {
        "0/5 * * * *": [
            "myapp.triggers.my_trigger.check_conditions"
        ]
    }
}
```

### Custom Awaiting Action

```python
# myapp/awaiting_actions/wait_for_approval.py

def wait_for_approval(action_node, variables):
    """Initial execution - send approval request"""

    node_data = json.loads(action_node.data)

    # Send approval request
    approval_request = create_approval_request(
        approver=node_data.get("approver"),
        document=variables.get("doc"),
        workflow_task=variables.get("task_name")
    )

    # Store state for resumption
    frappe.db.set_value(
        "Funnel Task",
        variables.get("task_name"),
        "awaiting_data",
        json.dumps({
            "approval_request": approval_request.name,
            "sent_at": frappe.utils.now()
        })
    )

    # Return waiting state
    return {
        "skip_task_creation": True,  # Don't create next tasks
        "skip_task_update": True,    # Keep task waiting
    }

def on_approval_received(approval_request_name, decision):
    """Resume handler - called when approval received"""

    # Find waiting task
    task = frappe.db.get_value(
        "Funnel Task",
        {
            "awaiting_data": ("like", f'%"{approval_request_name}"%'),
            "execution_status": "executing"
        },
        ["name", "workflow"],
        as_dict=1
    )

    if not task:
        return

    # Get workflow variables
    workflow = frappe.get_doc("Funnel Workflow", task.workflow)
    variables = json.loads(workflow.variables)

    # Update variables with approval decision
    variables["approval_decision"] = decision
    variables["approval_timestamp"] = frappe.utils.now()

    # Update workflow
    workflow.variables = json.dumps(variables, default=str)
    workflow.save()

    # Determine output handle based on decision
    source_handle = "approved" if decision == "approve" else "rejected"

    # Get next nodes for the specific output
    from nextai.funnel.doctype.funnel_task.utils.get_action_nodes import (
        get_next_action_nodes_with_source_handle_id
    )

    task_doc = frappe.get_doc("Funnel Task", task.name)
    next_nodes = get_next_action_nodes_with_source_handle_id(
        task_doc.target_node_id,
        source_handle
    )

    # Create next tasks
    for node in next_nodes:
        create_new_task(
            task.workflow,
            node.id,
            task_doc.target_node_id,
            task.name,
            task_info={"approval": decision}
        )

    # Mark task complete
    from nextai.funnel.doctype.funnel_task.utils.create_update_task import (
        update_task_status
    )
    from nextai.funnel.doctype.funnel_task import task_states

    update_task_status(
        task_doc,
        task_states.COMPLETED,
        {"result": {"decision": decision}}
    )

    # Queue next tasks
    queue_execute_pending_tasks()
```

## Working with Variables

### Variable Format

Variables are stored as JSON and support nested structures:

```python
variables = {
    "simple_value": "text",
    "number": 123,
    "array": [1, 2, 3],
    "object": {
        "nested": "value"
    },
    "doc": {
        "doctype": "Task",
        "name": "TASK-001",
        # Full document dict
    }
}
```

### Variable Substitution

Use the `format_with_variables` utility:

```python
from nextai.funnel.doctype.funnel_task.utils.format_with_variables import (
    format_with_variables
)

# Simple substitution
template = "Hello {{user_name}}"
result = format_with_variables(template, {"user_name": "John"})
# Result: "Hello John"

# Nested access
template = "Status: {{doc.status}}"
result = format_with_variables(template, {
    "doc": {"status": "Open"}
})
# Result: "Status: Open"

# Array access
template = "First item: {{items.0}}"
result = format_with_variables(template, {
    "items": ["apple", "banana"]
})
# Result: "First item: apple"
```

### Storing Output

Configure `variable_path_for_output` in node data:

```json
{
    "variable_path_for_output": "api_response"
}
```

Result will be stored at `variables["api_response"]`.

## Error Handling

### Node-Level Error Handling

```python
def my_action(action_node, variables):
    try:
        # Your logic
        return {"result": "success"}
    except ValidationError as e:
        # Handle specific error
        frappe.log_error(f"Validation failed: {e}")
        raise  # Re-raise for error flow
    except Exception as e:
        # Log and re-raise
        frappe.log_error(f"Unexpected error: {e}")
        raise
```

### Error Flow Configuration

Connect error output handle in workflow:

```javascript
// In workflow definition
{
    "edges": [
        {
            "source": "node1",
            "sourceHandle": "on_error",
            "target": "error_handler"
        }
    ]
}
```

### Global Error Handling

Implement workflow-level error handlers:

```python
def global_error_handler(workflow_name, error):
    """Handle workflow-level errors"""

    # Log error
    frappe.log_error(
        f"Workflow {workflow_name} failed: {error}",
        "Funnel Workflow Error"
    )

    # Update workflow status
    frappe.db.set_value(
        "Funnel Workflow",
        workflow_name,
        "status",
        "failed"
    )

    # Send notification
    notify_admin(workflow_name, error)
```

## Testing

### Unit Testing Nodes

```python
# test_my_node.py

import unittest
import frappe
from myapp.module import my_custom_node

class TestMyCustomNode(unittest.TestCase):

    def setUp(self):
        # Create mock action_node
        self.action_node = frappe._dict({
            "data": json.dumps({
                "config_field": "test_value"
            }),
            "id": "test_node_1",
            "type": "my_custom_node"
        })

        # Create test variables
        self.variables = {
            "test_var": "value"
        }

    def test_successful_execution(self):
        result = my_custom_node(self.action_node, self.variables)

        self.assertIn("result", result)
        self.assertFalse(result.get("skip_task_creation"))

    def test_error_handling(self):
        # Modify to cause error
        self.action_node.data = json.dumps({})

        with self.assertRaises(Exception):
            my_custom_node(self.action_node, self.variables)
```

### Integration Testing Workflows

```python
def test_workflow_execution():
    """Test complete workflow execution"""

    # Create test workflow
    workflow = create_test_workflow()

    # Trigger workflow
    trigger_workflow(workflow.name, test_data)

    # Execute pending tasks
    execute_all_pending_tasks()

    # Verify results
    workflow.reload()
    assert workflow.status == "finished"

    # Check variables
    variables = json.loads(workflow.variables)
    assert variables.get("result") == expected_value
```

## Performance Optimization

### 1. Batch Operations

```python
def process_bulk_items(action_node, variables):
    items = variables.get("items", [])

    # Bad: Individual operations
    # for item in items:
    #     frappe.db.set_value("Item", item, "status", "processed")

    # Good: Batch update
    frappe.db.sql("""
        UPDATE tabItem
        SET status = 'processed'
        WHERE name IN (%s)
    """ % ", ".join(["%s"] * len(items)), items)

    frappe.db.commit()
```

### 2. Async Processing

```python
def heavy_operation(action_node, variables):
    """Queue heavy operations"""

    # Queue the heavy task
    frappe.enqueue(
        "myapp.heavy_task",
        queue="long",
        task_id=variables.get("task_name"),
        data=variables.get("large_data")
    )

    # Return immediately
    return {
        "skip_task_creation": True,
        "skip_task_update": True
    }
```

### 3. Caching

```python
def cached_operation(action_node, variables):
    cache_key = f"funnel_cache_{variables.get('cache_key')}"

    # Try cache first
    cached_result = frappe.cache().get(cache_key)
    if cached_result:
        return {"result": cached_result}

    # Compute result
    result = expensive_computation()

    # Cache for 1 hour
    frappe.cache().set(cache_key, result, 3600)

    return {"result": result}
```

## Security Best Practices

### 1. Input Validation

```python
def secure_action(action_node, variables):
    # Validate inputs
    user_input = variables.get("user_input", "")

    # Sanitize
    if not isinstance(user_input, str):
        raise ValueError("Invalid input type")

    if len(user_input) > 1000:
        raise ValueError("Input too long")

    # Escape for SQL if needed
    safe_input = frappe.db.escape(user_input)

    # Process safely
    return process_input(safe_input)
```

### 2. Permission Checks

```python
def check_permissions(action_node, variables):
    doc_name = variables.get("doc_name")

    # Check read permission
    if not frappe.has_permission("DocType", "read", doc_name):
        raise frappe.PermissionError

    # Check specific permission
    doc = frappe.get_doc("DocType", doc_name)
    doc.check_permission("write")

    # Process with permissions verified
    return process_document(doc)
```

### 3. Rate Limiting

```python
def rate_limited_action(action_node, variables):
    user = variables.get("trigger_user_id")

    # Check rate limit
    cache_key = f"rate_limit_{user}_{action_node.type}"
    count = frappe.cache().get(cache_key) or 0

    if count >= 10:  # Max 10 per minute
        raise Exception("Rate limit exceeded")

    # Increment counter
    frappe.cache().set(cache_key, count + 1, 60)

    # Process request
    return process_request()
```

## Debugging

### Enable Debug Logging

```python
# In your node
import frappe

def debug_node(action_node, variables):
    # Log entry
    frappe.logger().debug(f"Entering node: {action_node.type}")
    frappe.logger().debug(f"Variables: {variables}")

    try:
        result = process()
        frappe.logger().debug(f"Result: {result}")
        return result
    except Exception as e:
        frappe.logger().error(f"Error in node: {e}")
        raise
```

### Task Inspection

```python
# Debug helper to inspect task state
def inspect_task(task_name):
    task = frappe.get_doc("Funnel Task", task_name)

    print(f"Task: {task.name}")
    print(f"Status: {task.execution_status}")
    print(f"Node: {task.target_node_id}")

    # Get workflow variables
    workflow = frappe.get_doc("Funnel Workflow", task.workflow)
    variables = json.loads(workflow.variables)
    print(f"Variables: {json.dumps(variables, indent=2)}")

    # Check execution info
    if task.execution_info:
        info = json.loads(task.execution_info)
        print(f"Execution Info: {json.dumps(info, indent=2)}")
```

### Workflow Visualization

```python
def visualize_workflow(workflow_name):
    """Generate workflow execution graph"""

    tasks = frappe.get_all(
        "Funnel Task",
        filters={"workflow": workflow_name},
        fields=["name", "target_node_id", "parent_task", "execution_status"]
    )

    # Build execution tree
    for task in tasks:
        indent = "  " * count_depth(task, tasks)
        status_icon = {
            "completed": "✓",
            "failed": "✗",
            "executing": "→",
            "pending": "○"
        }.get(task.execution_status, "?")

        print(f"{indent}{status_icon} {task.target_node_id}")
```

## Common Patterns

### 1. Approval Workflow

```python
# Multi-level approval pattern
def approval_workflow():
    return {
        "nodes": [
            {"id": "start", "type": "manual_trigger"},
            {"id": "level1", "type": "wait_for_approval", "data": {"approver": "manager"}},
            {"id": "level2", "type": "wait_for_approval", "data": {"approver": "director"}},
            {"id": "approved", "type": "update_status", "data": {"status": "Approved"}},
            {"id": "rejected", "type": "update_status", "data": {"status": "Rejected"}}
        ],
        "edges": [
            {"source": "start", "target": "level1"},
            {"source": "level1", "sourceHandle": "approved", "target": "level2"},
            {"source": "level1", "sourceHandle": "rejected", "target": "rejected"},
            {"source": "level2", "sourceHandle": "approved", "target": "approved"},
            {"source": "level2", "sourceHandle": "rejected", "target": "rejected"}
        ]
    }
```

### 2. Retry Pattern

```python
def retry_on_failure(action_node, variables):
    max_retries = 3
    retry_count = variables.get("retry_count", 0)

    try:
        # Attempt operation
        result = risky_operation()
        return {"result": result}
    except Exception as e:
        if retry_count < max_retries:
            # Update retry count
            variables["retry_count"] = retry_count + 1

            # Re-queue same task
            return {
                "source_handle_id": "retry",
                "task_info": {"retry_count": retry_count + 1}
            }
        else:
            # Max retries reached
            raise Exception(f"Failed after {max_retries} retries: {e}")
```

### 3. Parallel Processing

```python
def split_and_process(action_node, variables):
    items = variables.get("items", [])

    # Split into chunks
    chunk_size = 10
    chunks = [items[i:i+chunk_size] for i in range(0, len(items), chunk_size)]

    # Store chunks in variables
    for i, chunk in enumerate(chunks):
        variables[f"chunk_{i}"] = chunk

    # Return with parallel output
    return {
        "result": {"chunk_count": len(chunks)},
        "source_handle_id": "parallel"  # Connected to multiple process nodes
    }
```

---

**Last Updated:** 2025-09-14 11:58:01.382261
