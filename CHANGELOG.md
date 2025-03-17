## [2025-02-07](https://github.com/chromonav/chatnext/pull/266)

### Added
- Introduced `limit`, `search`, and `order_by` parameters for enhanced filtering and pagination in list retrieval.

### Changed
- Improved SQL queries for sorting, filtering, and pagination in `get_list`.

### Fixed
- Resolved session data retrieval issues by replacing `frappe.get_doc` with `frappe.db.get_value`.
- Corrected handling of "Un Answered" sorting and default session selection.