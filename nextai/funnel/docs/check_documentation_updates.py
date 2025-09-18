#!/usr/bin/env python3
"""
Helper script to check which Funnel node documentation needs updating.
This script compares timestamps between funnel_node.json and documentation files.

Usage:
    python3 check_documentation_updates.py              # Check all nodes
    python3 check_documentation_updates.py node_name    # Check specific node

The script automatically detects your location from:
- Current working directory (if in bench or app directory)
- Script location (when called from elsewhere)
- FRAPPE_BENCH_PATH environment variable (as fallback)

Before updating documentation:
1. Run this script to see what needs updating
2. Review existing similar node documentation for style consistency
3. Check the Python implementation in the corresponding file
4. Update both the raw timestamp comment and formatted date
"""

import json
import os
import re
import sys
from pathlib import Path

# Try to determine paths based on current working directory or script location
def get_paths():
    # Start from current working directory
    cwd = os.getcwd()

    # Check if we're in a bench directory (has 'apps' folder)
    apps_dir = os.path.join(cwd, 'apps')
    if os.path.exists(apps_dir) and os.path.isdir(apps_dir):
        bench_path = cwd
        app_path = os.path.join(bench_path, 'apps/nextai')
        if os.path.exists(app_path):
            return bench_path, app_path

    # Check if we're in the nextai app directory
    if 'apps/nextai' in cwd:
        # Extract the bench path from current path
        parts = cwd.split('apps/nextai')
        bench_path = parts[0].rstrip('/')
        app_path = os.path.join(bench_path, 'apps/nextai')
        if os.path.exists(app_path):
            return bench_path, app_path

    # Try from script location as fallback
    script_path = os.path.dirname(os.path.abspath(__file__))
    if 'apps/nextai' in script_path:
        parts = script_path.split('apps/nextai')
        bench_path = parts[0].rstrip('/')
        app_path = os.path.join(bench_path, 'apps/nextai')
        if os.path.exists(app_path):
            return bench_path, app_path

    # Last resort - check environment variable
    bench_path = os.environ.get('FRAPPE_BENCH_PATH', os.path.expanduser('~/frappe-bench'))
    app_path = os.path.join(bench_path, 'apps/nextai')

    return bench_path, app_path

BENCH_PATH, APP_PATH = get_paths()

def get_node_timestamps():
    """Extract all node timestamps from funnel_node.json"""
    funnel_json_path = os.path.join(APP_PATH, 'nextai/fixtures/funnel_node.json')

    if not os.path.exists(funnel_json_path):
        return None, "funnel_node.json not found"

    try:
        with open(funnel_json_path, 'r') as f:
            nodes = json.load(f)

        timestamps = {}
        for node in nodes:
            name = node.get('name', '')
            modified = node.get('modified', '')
            category = node.get('category', '')
            element_type = node.get('element_type', '')
            label = node.get('label', '')

            if name:
                timestamps[name] = {
                    'modified': modified,
                    'category': category,
                    'element_type': element_type,
                    'label': label
                }

        return timestamps, None
    except Exception as e:
        return None, f"Error reading funnel_node.json: {e}"

def get_doc_timestamp(node_name):
    """Get timestamp from a specific documentation file"""
    doc_path = os.path.join(APP_PATH, f'nextai/funnel/docs/nodes/{node_name}.md')

    if not os.path.exists(doc_path):
        return None, "not_found"

    try:
        with open(doc_path, 'r') as f:
            first_line = f.readline().strip()

        # Extract timestamp from HTML comment
        if first_line.startswith('<!-- Last Updated:'):
            match = re.search(r'<!-- Last Updated: (.+?) -->', first_line)
            if match:
                return match.group(1), "ok"

        return None, "no_comment"
    except Exception as e:
        return None, f"error: {e}"

def check_all_nodes():
    """Check all nodes and return status"""
    node_timestamps, error = get_node_timestamps()
    if error:
        return {"error": error}

    results = {
        "total": len(node_timestamps),
        "up_to_date": [],
        "needs_update": [],
        "missing_docs": [],
        "missing_comment": [],
        "by_category": {}
    }

    for node_name, node_info in node_timestamps.items():
        node_modified = node_info['modified']
        category = node_info['category']

        # Initialize category if not exists
        if category not in results["by_category"]:
            results["by_category"][category] = {
                "up_to_date": [],
                "needs_update": [],
                "missing_docs": []
            }

        doc_timestamp, status = get_doc_timestamp(node_name)

        if status == "not_found":
            results["missing_docs"].append(node_name)
            results["by_category"][category]["missing_docs"].append(node_name)
        elif status == "no_comment":
            results["missing_comment"].append(node_name)
            results["by_category"][category]["needs_update"].append({
                "node": node_name,
                "issue": "missing_comment"
            })
        elif status == "ok":
            if doc_timestamp == node_modified:
                results["up_to_date"].append(node_name)
                results["by_category"][category]["up_to_date"].append(node_name)
            else:
                update_info = {
                    "node": node_name,
                    "label": node_info['label'],
                    "category": category,
                    "current": doc_timestamp,
                    "expected": node_modified
                }
                results["needs_update"].append(update_info)
                results["by_category"][category]["needs_update"].append(update_info)

    return results

def get_specific_node(node_name):
    """Get timestamps for a specific node"""
    node_timestamps, error = get_node_timestamps()
    if error:
        return {"error": error}

    if node_name not in node_timestamps:
        return {"error": f"Node '{node_name}' not found in funnel_node.json"}

    node_info = node_timestamps[node_name]
    doc_timestamp, status = get_doc_timestamp(node_name)

    return {
        "node": node_name,
        "label": node_info['label'],
        "category": node_info['category'],
        "element_type": node_info['element_type'],
        "funnel_json_timestamp": node_info['modified'],
        "doc_timestamp": doc_timestamp,
        "doc_status": status,
        "needs_update": doc_timestamp != node_info['modified'] if doc_timestamp else True
    }

def print_results(results):
    """Pretty print the results"""
    if "error" in results:
        print(f"❌ Error: {results['error']}")
        return

    print(f"\n📊 Documentation Status Summary")
    print(f"{'='*50}")
    print(f"Total Nodes: {results['total']}")
    print(f"✅ Up to date: {len(results['up_to_date'])}")
    print(f"⚠️  Needs update: {len(results['needs_update'])}")
    print(f"❌ Missing docs: {len(results['missing_docs'])}")
    print(f"⚠️  Missing comment: {len(results['missing_comment'])}")

    if results['needs_update']:
        print(f"\n📝 Nodes Needing Documentation Updates:")
        print(f"{'-'*50}")
        for item in results['needs_update']:
            print(f"• {item['node']} ({item['label']})")
            print(f"  Category: {item['category']}")
            print(f"  Current: {item['current']}")
            print(f"  Expected: {item['expected']}")
            print()

    if results['missing_docs']:
        print(f"\n❌ Missing Documentation Files:")
        print(f"{'-'*50}")
        for node in results['missing_docs']:
            print(f"• {node}")

    if results['missing_comment']:
        print(f"\n⚠️  Files Missing Timestamp Comment:")
        print(f"{'-'*50}")
        for node in results['missing_comment']:
            print(f"• {node}")

    # Category breakdown
    print(f"\n📁 Status by Category:")
    print(f"{'-'*50}")
    for category, cat_results in results['by_category'].items():
        up_count = len(cat_results['up_to_date'])
        need_count = len(cat_results['needs_update'])
        miss_count = len(cat_results['missing_docs'])
        total = up_count + need_count + miss_count

        if total > 0:
            print(f"\n{category}:")
            print(f"  ✅ Up to date: {up_count}")
            if need_count > 0:
                print(f"  ⚠️  Needs update: {need_count}")
            if miss_count > 0:
                print(f"  ❌ Missing: {miss_count}")

def main():
    """Main execution"""
    # Show which path is being used (helpful for debugging)
    if not os.path.exists(APP_PATH):
        print(f"⚠️  Warning: App path not found: {APP_PATH}")
        print(f"📍 Current directory: {os.getcwd()}")
        print(f"💡 Tip: Run from your bench directory or inside apps/nextai")
        sys.exit(1)

    # Check if specific node was requested
    if len(sys.argv) > 1:
        node_name = sys.argv[1]
        print(f"\n🔍 Checking specific node: {node_name}")
        node_info = get_specific_node(node_name)

        if "error" in node_info:
            print(f"❌ {node_info['error']}")
        else:
            print(f"\nNode: {node_info['node']}")
            print(f"Label: {node_info['label']}")
            print(f"Category: {node_info['category']}")
            print(f"Type: {node_info['element_type']}")
            print(f"Funnel JSON: {node_info['funnel_json_timestamp']}")
            print(f"Documentation: {node_info['doc_timestamp']}")
            print(f"Status: {node_info['doc_status']}")
            print(f"Needs Update: {'Yes ⚠️' if node_info['needs_update'] else 'No ✅'}")
    else:
        # Check all nodes
        results = check_all_nodes()
        print_results(results)

if __name__ == "__main__":
    main()