frappe.provide("frappe.search");
import "./../chatnext/index.js"

frappe.call({
    method: 'nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_assistant_enabled',
    callback: (r) => {
        if (r.message == 1) {
            const el = document.createElement('chatnext-app')
            // Add csrf token to the window object so that react-frappe-sdk can access it
            window.csrf_token = window.frappe.csrf_token;
            // Remove the existing search bar
            setTimeout(() => {
                document.body.getElementsByClassName('search-bar')[0].remove();
            }, 1000);
            el.logo_img = "https://cdn.discordapp.com/attachments/1074768938166145095/1098603240460922890/Frame_1500.png"
            el.apiExecutor = function (obj) {
                console.log("executed", obj)
            }
            el.getChatContext = function (obj) {
                return ({
                    "route": "",
                    "user": "",
                })
            }
            function deduplicate(options) {
                var out = [],
                    routes = [];
                options.forEach(function (option) {
                    if (option.route) {
                        if (
                            option.route[0] === "List" &&
                            option.route[2] !== "Report" &&
                            option.route[2] !== "Inbox"
                        ) {
                            option.route.splice(2);
                        }

                        var str_route =
                            typeof option.route === "string" ? option.route : option.route.join("/");
                        if (routes.indexOf(str_route) === -1) {
                            out.push(option);
                            routes.push(str_route);
                        } else {
                            var old = routes.indexOf(str_route);
                            if (out[old].index < option.index && !option.recent) {
                                out[old] = option;
                            }
                        }
                    } else {
                        out.push(option);
                        routes.push("");
                    }
                });
                return out;
            };

            // Get search context will be added @getSearchContext
            el.handleRouteClick = function (route) {
                console.log("clicked", route)
                frappe.set_route(route);

            };

            el.getSearchContext = function (obj) {
                if (obj.length <= 1) return ({
                    "results": [],
                })
                var options = frappe.search.utils
                    .get_creatables(obj)
                    .concat(
                        frappe.search.utils.get_search_in_list(obj),
                        frappe.search.utils.get_doctypes(obj),
                        frappe.search.utils.get_reports(obj),
                        frappe.search.utils.get_pages(obj),
                        frappe.search.utils.get_workspaces(obj),
                        frappe.search.utils.get_dashboards(obj),
                        frappe.search.utils.get_recent_pages(obj || ""),
                        frappe.search.utils.get_executables(obj)
                    );
                options.sort(function (a, b) {
                    return b.index - a.index;
                });
                console.log("options", options)
                return ({
                    "results": deduplicate(options),
                })
            };

            el.handleNewClick = (item) => {
                item.onclick(item.match);
            };

            document.body.appendChild(el)
        }
    }
})
// example of how to call native ui
// window.nativeInterface.execute("dialCall",{tel:"+918805189711"})


// window.nativeInterface.nextAilogout = async function () {
//     // alert(window.isApp)
//     if (!window.isApp) { return frappe.app.logout() }
//     const t = await window.nativeInterface.execute("getPushToken")
//     // const t = {"data":"EXpo[XXXX]"}
//     //deregister token
//     frappe.call({
//         method: "nextai.token.de_register",
//         args: {
//             token: t,
//         },
//         callback: function (r) {
//             if (r.message == true) {
//                 console.log("Token Deleted")
//             }
//             else {
//                 console.log(r.message)
//             }
//         }
//     })
//     await window.nativeInterface.execute("clearSession")
//     frappe.app.logout()
// }


// window.nativeInterface.registerInterfacingFunction("swipeFromLeftEdge", function () {
//     // if (frappe.is_mobile() && window.isApp) {
//     //     // this will always open the default sidebar, our intenetion is that 
//     //     document.querySelector(".sidebar-toggle-btn").click() 
//     // }
// })
frappe.router.on("change", () => {
    console.log("frappe.route_history_queue", frappe.route_history_queue)
});
