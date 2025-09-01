// Copyright (c) 2025, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Module Category", {
    refresh(frm) {
        // Store previous modules to detect changes
        frm._previous_modules = JSON.stringify(frm.doc.modules || []);
        
        // Set up interval to check for changes
        if (frm._module_checker) {
            clearInterval(frm._module_checker);
        }
        
        frm._module_checker = setInterval(() => {
            const current_modules = JSON.stringify(frm.doc.modules || []);
            if (current_modules !== frm._previous_modules) {
                // Parse to find differences
                const prev = JSON.parse(frm._previous_modules);
                const curr = JSON.parse(current_modules);
                
                // Find added modules
                curr.forEach(module => {
                    if (!prev.find(m => m.name === module.name)) {
                        if (module.module) {
                            frappe.call({
                                method: 'frappe.client.get_list',
                                args: {
                                    doctype: 'DocType',
                                    filters: {
                                        module: module.module
                                    },
                                    fields: ['name'],
                                    limit_page_length: 0
                                },
                                callback: function(response) {
                                    if (response.message && response.message.length > 0) {
                                        // Get existing doctypes to avoid duplicates
                                        const existing_doctypes = (frm.doc.doctypes || []).map(row => row.doc_type);
                                        
                                        response.message.forEach(dt => {
                                            if (!existing_doctypes.includes(dt.name)) {
                                                frm.add_child('doctypes', {
                                                    doc_type: dt.name
                                                });
                                                existing_doctypes.push(dt.name);
                                            }
                                        });
                                        
                                        // Fix idx sequence
                                        frm.doc.doctypes.forEach((row, index) => {
                                            row.idx = index + 1;
                                        });
                                        
                                        frm.refresh_field('doctypes');
                                    }
                                }
                            });
                        }
                    }
                });
                
                // Find removed modules
                prev.forEach(module => {
                    if (!curr.find(m => m.name === module.name)) {
                        if (module.module) {
                            frappe.call({
                                method: 'frappe.client.get_list',
                                args: {
                                    doctype: 'DocType',
                                    filters: {
                                        module: module.module
                                    },
                                    fields: ['name'],
                                    limit_page_length: 0
                                },
                                callback: function(response) {
                                    if (response.message && response.message.length > 0) {
                                        const doctypes_to_remove = response.message.map(dt => dt.name);
                                        
                                        // Only remove doctypes that belong to the removed module
                                        frm.doc.doctypes = (frm.doc.doctypes || []).filter(row => 
                                            !doctypes_to_remove.includes(row.doc_type)
                                        );
                                        
                                        // Fix idx sequence after removal
                                        frm.doc.doctypes.forEach((row, index) => {
                                            row.idx = index + 1;
                                        });
                                        
                                        frm.refresh_field('doctypes');
                                    }
                                }
                            });
                        }
                    }
                });
                
                frm._previous_modules = current_modules;
            }
        }, 1000);
    },
    
    before_save(frm) {
        if (frm._module_checker) {
            clearInterval(frm._module_checker);
        }
    }
});
