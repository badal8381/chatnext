import "chatnext-ui/dist/index";

frappe.provide("frappe.search");

window.nativeInterface.execute("getPushToken").then((r) => {
  window.nativeInterface.logToNative({ r: "hello" });

  frappe.call({
    method: "nextai.token.register",
    args: {
      token: r,
    },
    callback: (r) => {
      window.nativeInterface.logToNative({ r });
    },
  });
});

frappe.call({
  method:
    "nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_assistant_enabled",
  callback: (r) => {
    const cssBundlePath =
      "/assets/nextai/node_modules/chatnext-ui/dist/index.css";
    const cssElement = document.createElement("link");
    cssElement.rel = "stylesheet";
    cssElement.href = cssBundlePath;
    document.head.appendChild(cssElement);
    if (r.message == 1) {
      const el = document.createElement("chatnext-app");
      el.setAttribute("id", "webgg");
      // Add csrf token to the window object so that react-frappe-sdk can access it
      window.csrf_token = window.frappe.csrf_token;
      // Remove the existing search bar
      setTimeout(() => {
        document.body.getElementsByClassName("search-bar")[0].remove();
      }, 1000);
      el.logo_img =
        "https://cdn.discordapp.com/attachments/1074768938166145095/1098603240460922890/Frame_1500.png";
      el.apiExecutor = function (obj) {
        console.log("executed", obj);
      };
      el.getChatContextRoute = function () {
        console.log("getChatContextRoute", frappe.get_route());
        return frappe.get_route();
      };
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
              typeof option.route === "string"
                ? option.route
                : option.route.join("/");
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
      }

      // Get search context will be added @getSearchContext
      const handleRouteClick = function (route) {
        frappe.set_route(route);
      };

      const getSearchContext = function (obj) {
        if (obj.length <= 1)
          return {
            results: [],
          };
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
        return {
          results: deduplicate(options),
        };
      };

      window.frappe.getSearchFunc = getSearchContext;
      window.frappe.handleRouteClick = handleRouteClick;

      el.handleRouteClick = handleRouteClick;
      el.getSearchContext = getSearchContext;

      el.handleNewClick = (item) => {
        item.onclick(item.match);
      };

      document.body.appendChild(el);
    }
  },
});
// example of how to call native ui
// window.nativeInterface.execute("dialCall",{tel:"+918805189711"})

window.nativeInterface.nextAilogout = async function () {
  // alert(window.isApp)
  if (!window.isApp) {
    return frappe.app.logout();
  }
  const t = await window.nativeInterface.execute("getPushToken");
  window.nativeInterface.logToNative({ t });
  //deregister token
  frappe.call({
    method: "nextai.token.de_register",
    args: {
      token: {
        data: t,
      },
    },
    callback: function (r) {
      if (r.message == true) {
        window.nativeInterface.logToNative("Token Deleted");
      } else {
        console.log(r.message);
      }
    },
  });
  frappe.app.logout();
};

// frappe.router.on("change", () => {
//     console.log("frappe.route_history_queue", frappe.route_history_queue)
// });

frappe.router.on("change", () => {
  if (
    window.isApp &&
    frappe.router.current_route?.[0].toLowerCase() === "print"
  ) {
    // window.nativeInterface.execute("mobilePrintUI", {
    //   paths: frappe.router.current_route,
    // });
    requestMobilePrintUI();
  }
});

const requestMobilePrintUI = () => {
  const paths = frappe.router.current_route;
  if (paths?.[0].toLowerCase() === "print" && paths.length >= 3) {
    console.log("Cur Page", cur_page);
    cur_page?.page?.page?.clear_primary_action();
    cur_page?.page?.page?.clear_menu();

    cur_page?.page?.page?.add_menu_item("Print Settings", () => {
      frappe.set_route("Form", "Print Settings");
    });
    cur_page?.page?.page?.add_menu_item(
      "Refresh",
      () => window.location.reload(),
      "octicon octicon-sync"
    );

    cur_page?.page?.page?.set_primary_action("Share", async () => {
      console.log("Share Clicked", frappe.router.current_route);
      const paths = frappe.router.current_route;
      // get PDF Doc

      frappe
        .call({
          method: "nextai.api.webhook.download_pdf",
          args: {
            docType: paths[1],
            name: paths[2],
          },
          /**
           * Return data in following json format
           * {
           *    filename: <name>.pdf
           *    fileContent: <file in bytes format>
           *    responseType: "download"
           * }
           */
          callback: (res) => {
            const binary = String.fromCharCode(...res.fileContent);
            const base64String = btoa(binary);
            window.nativeInterface.execute("share", {
              mimeType: "application/pdf",
              message: res.name,
              rawFile: base64String,
            });
          },
        })
        .catch((e) => {
          // Handle error
          window.nativeInterface.logToNative(e);
        });
    });
  }
};
