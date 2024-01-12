frappe.listview_settings['Lead'] = {
    onload: function (list_view) {
        list_view.page.add_action_item("Create a Broadcast Group", () => {
            const selectedLeads = list_view?.get_checked_items(true); console.log(selectedLeads)
            const broadCastDialog = new frappe.ui.Dialog({
                title: "Create a BroadCast Group",
                fields: [
                    {
                        fieldtype: "Link",
                        label: "Name",
                        options: "Broadcast Group",
                        fieldname: "group_name",
                        reqd: true,
                    },
                ],
                size: "small",
                primary_action_label: "Join",

                primary_action: async function (values) {

                    const payload = {
                        "group_members": selectedLeads?.map((lead) => { return { member_name: lead } }) || []
                    }

                    try {
                        const headers = new Headers()
                        headers.append('X-Frappe-CSRF-Token', frappe.csrf_token)
                        headers.append('content', 'application/json')
                        const groupName = values.group_name
                        const doc = await fetch(`/api/resource/Broadcast Group/${groupName}`, { headers: headers })
                        const docData = await doc.json()
                        const newGroupMembers = payload.group_members || []
                        for (const groupMember of newGroupMembers) {
                            const whatsappId = await fetch(`/api/method/nextai.api.get_whatsapp.get_whatsapp?docname=${groupMember.member_name}`, {
                                method: 'GET',
                                headers: headers
                            }).then((res) => res.json())
                            groupMember.whatsapp_number = whatsappId.message;
                        }
                        payload.group_members = [...(docData.data.group_members || []), ...payload.group_members]
                        group_hash = {}

                        payload.group_members = payload.group_members.filter((member, index, array) => {
                            if (!group_hash[member.member_name]) {
                                group_hash[member.member_name] = 1
                                return true
                            }
                            else return false
                        })

                        const res = await fetch(`/api/resource/Broadcast Group/${groupName}`, {
                            method: 'PUT',
                            headers: headers, body: JSON.stringify(payload)
                        })

                        if (res.status === 200) {
                            broadCastDialog.hide();
                            const json = await res.json()

                            frappe.msgprint({
                                title: __('Success'),
                                message: __('Broadcast Group Joined Successfully'),
                                primary_action: {
                                    action(values) {
                                        frappe.set_route("app", "broadcast-group", groupName)
                                    }
                                }
                            });
                        }

                    }

                    catch (e) {

                    }

                },
            });

            broadCastDialog.show();
        })



    }
}