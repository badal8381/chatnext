import "chatnext-ui/dist/index";
import { get_bookmarks } from "./search_bookmark";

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

new Promise((resolve, reject) => {
  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Chatnext Bookmark",
      fields: "*",
    },
    callback: (r) => {
      window.frappe.boot.chatnextBookmarks = [...r.message];
      resolve();
    },
    error: (e) => {
      reject(e);
    },
  });
})
  .then(() => {
      frappe.call({
        method:
          "nextai.nextai.doctype.chatnext_settings.chatnext_settings.is_assistant_enabled",
        callback: (r) => {
          if (r.message == 1) {
            // Add csrf token to the window object so that react-frappe-sdk can access it
            window.csrf_token = window.frappe.csrf_token;

            let el;

            if (frappe.boot.desk_settings.search_bar === 1) {
              el = document.createElement("chatnext-app");
              el.logo_img =
                "https://cdn.discordapp.com/attachments/1074768938166145095/1098603240460922890/Frame_1500.png";
              el.apiExecutor = function (obj) {
                console.log("executed", obj);
              };
              el.getChatContextRoute = function () {
                console.log("getChatContextRoute", frappe.get_route());
                return frappe.get_route();
              };
            }

            function deduplicate(options) {
              const out = [],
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

                  const str_route =
                    typeof option.route === "string"
                      ? option.route
                      : option.route.join("/");
                  if (routes.indexOf(str_route) === -1) {
                    out.push(option);
                    routes.push(str_route);
                  } else {
                    const old = routes.indexOf(str_route);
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

              const options = frappe.search.utils
                .get_creatables(obj)
                .concat(
                  get_bookmarks(obj),
                  frappe.search.utils.get_search_in_list(obj),
                  frappe.search.utils.get_doctypes(obj),
                  frappe.search.utils.get_reports(obj),
                  frappe.search.utils.get_pages(obj),
                  frappe.search.utils.get_workspaces(obj),
                  frappe.search.utils.get_dashboards(obj),
                  frappe.search.utils.get_recent_pages(obj || ""),
                  frappe.search.utils.get_executables(obj),
                );
              options.sort(function (a, b) {
                return b.index - a.index;
              });
              return {
                results: deduplicate(options),
              };
            };

            el.handleRouteClick = handleRouteClick;
            el.getSearchContext = getSearchContext;

            el.handleNewClick = (item) => {
              item.onclick(item.match);
            };

            document.body.appendChild(el);
            localStorage.setItem("isChatNextEnabled", true);
          } else {
            setTimeout(() => {
              const frappeAwesoneBar =
                document?.body?.getElementsByClassName("search-bar")?.[0];
              frappeAwesoneBar && (frappeAwesoneBar.style.display = "flex");
            }, 50);
            localStorage.setItem("isChatNextEnabled", false);
          }
        },
      });
  })
  .catch((e) => {
    console.error(e);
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
      if (r.message) {
        window.nativeInterface.logToNative("Token Deleted");
      } else {
        console.log(r.message);
      }
    },
  });
  window.nativeInterface
    .execute("logout")
    .then(() => {
      frappe.app.logout();
    })
    .catch((e) => {
      console.log(e);
      frappe.app.logout();
    });
};

// frappe.router.on("change", () => {
//     console.log("frappe.route_history_queue", frappe.route_history_queue)
// });

document.addEventListener("click", function (event) {
  setTimeout(() => {
    const ancherTabs = document.querySelectorAll(
      ".nav.nav-tabs.card-header-tabs .nav-item a"
    );
    ancherTabs?.forEach((anchorTag) => {
      anchorTag.removeAttribute("href");
    });
  }, 1000);
});

frappe.router.on("change", () => {
  const taskManagerIcon = document.querySelector(".task-manager-icon");
  if (!taskManagerIcon) {
    const navListParent = document.querySelector(
      ".navbar-collapse .navbar-nav"
    );
    const listItem = document.createElement("li");
    listItem.innerHTML = `
    <a
    aria-haspopup="true"
    aria-expanded="true"
    href="/app/task_manager"
    >
    <span >
      <svg width="16" height="16" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path fill-rule="evenodd" clip-rule="evenodd" d="M2.08334 17.5H10.6333C10.7439 17.5 10.8498 17.5439 10.928 17.6221C11.0061 17.7002 11.05 17.8062 11.05 17.9167C11.05 18.0272 11.0061 18.1332 10.928 18.2113C10.8498 18.2895 10.7439 18.3334 10.6333 18.3334H2.08334C1.80975 18.3334 1.53884 18.2795 1.28608 18.1748C1.03332 18.0701 0.80365 17.9166 0.610195 17.7232C0.416739 17.5297 0.263282 17.3 0.158584 17.0473C0.0538871 16.7945 0 16.5236 0 16.25V3.75C0 3.19747 0.219494 2.66756 0.610195 2.27686C1.0009 1.88616 1.5308 1.66667 2.08334 1.66667H3.54167V1.45833C3.54167 1.07156 3.69532 0.700627 3.96881 0.427136C4.2423 0.153646 4.61323 0 5.00001 0C5.38678 0 5.75771 0.153646 6.0312 0.427136C6.30469 0.700627 6.45834 1.07156 6.45834 1.45833V1.66667H11.875V1.45833C11.875 1.07156 12.0287 0.700627 12.3021 0.427136C12.5756 0.153646 12.9466 0 13.3333 0C13.7201 0 14.0911 0.153646 14.3645 0.427136C14.638 0.700627 14.7917 1.07156 14.7917 1.45833V1.66667H16.25C16.5236 1.66667 16.7945 1.72056 17.0473 1.82525C17.3 1.92995 17.5297 2.08341 17.7232 2.27686C17.9166 2.47032 18.0701 2.69998 18.1748 2.95275C18.2795 3.20551 18.3334 3.47642 18.3334 3.75V10.6333C18.3334 10.7439 18.2895 10.8498 18.2113 10.928C18.1332 11.0061 18.0272 11.05 17.9167 11.05C17.8062 11.05 17.7002 11.0061 17.6221 10.928C17.5439 10.8498 17.5 10.7439 17.5 10.6333V7.08334H0.833334V16.25C0.833334 16.5815 0.96503 16.8995 1.19945 17.1339C1.43387 17.3683 1.75181 17.5 2.08334 17.5ZM12.8997 1.01639C12.7825 1.1336 12.7167 1.29257 12.7167 1.45833V2.70834C12.7167 2.8741 12.7825 3.03307 12.8997 3.15028C13.0169 3.26749 13.1759 3.33334 13.3417 3.33334C13.5074 3.33334 13.6664 3.26749 13.7836 3.15028C13.9008 3.03307 13.9667 2.8741 13.9667 2.70834V1.45833C13.9667 1.29257 13.9008 1.1336 13.7836 1.01639C13.6664 0.899182 13.5074 0.833334 13.3417 0.833334C13.1759 0.833334 13.0169 0.899182 12.8997 1.01639ZM4.5664 1.01639C4.44919 1.1336 4.38334 1.29257 4.38334 1.45833V2.70834C4.38334 2.8741 4.44919 3.03307 4.5664 3.15028C4.68361 3.26749 4.84258 3.33334 5.00834 3.33334C5.1741 3.33334 5.33307 3.26749 5.45028 3.15028C5.56749 3.03307 5.63334 2.8741 5.63334 2.70834V1.45833C5.63334 1.29257 5.56749 1.1336 5.45028 1.01639C5.33307 0.899182 5.1741 0.833334 5.00834 0.833334C4.84258 0.833334 4.68361 0.899182 4.5664 1.01639ZM3.54167 2.5H2.08334C1.75181 2.5 1.43387 2.6317 1.19945 2.86612C0.96503 3.10054 0.833334 3.41848 0.833334 3.75V6.25001H17.5V3.75C17.5 3.41848 17.3683 3.10054 17.1339 2.86612C16.8995 2.6317 16.5815 2.5 16.25 2.5H14.7917V2.70834C14.7917 3.09511 14.638 3.46604 14.3645 3.73953C14.0911 4.01303 13.7201 4.16667 13.3333 4.16667C12.9466 4.16667 12.5756 4.01303 12.3021 3.73953C12.0287 3.46604 11.875 3.09511 11.875 2.70834V2.5H6.45834V2.70834C6.45834 3.09511 6.30469 3.46604 6.0312 3.73953C5.75771 4.01303 5.38678 4.16667 5.00001 4.16667C4.61323 4.16667 4.2423 4.01303 3.96881 3.73953C3.69532 3.46604 3.54167 3.09511 3.54167 2.70834V2.5ZM4.79167 8.95834H3.54167C3.31155 8.95834 3.125 9.14489 3.125 9.37501V10.625C3.125 10.8551 3.31155 11.0417 3.54167 11.0417H4.79167C5.02179 11.0417 5.20834 10.8551 5.20834 10.625V9.37501C5.20834 9.14489 5.02179 8.95834 4.79167 8.95834ZM8.54168 8.95834H9.79168C10.0218 8.95834 10.2083 9.14489 10.2083 9.37501V10.625C10.2083 10.8551 10.0218 11.0417 9.79168 11.0417H8.54168C8.31156 11.0417 8.12501 10.8551 8.12501 10.625V9.37501C8.12501 9.14489 8.31156 8.95834 8.54168 8.95834ZM13.5185 12.3689C14.2037 11.911 15.0093 11.6667 15.8334 11.6667C16.9384 11.6667 17.9982 12.1057 18.7796 12.8871C19.561 13.6685 20 14.7283 20 15.8334C20 16.6574 19.7557 17.463 19.2978 18.1482C18.84 18.8334 18.1892 19.3675 17.4279 19.6829C16.6665 19.9982 15.8287 20.0807 15.0205 19.92C14.2122 19.7592 13.4698 19.3624 12.8871 18.7796C12.3044 18.1969 11.9075 17.4545 11.7467 16.6462C11.586 15.838 11.6685 15.0002 11.9839 14.2388C12.2992 13.4775 12.8333 12.8267 13.5185 12.3689ZM13.9815 18.6049C14.5296 18.9712 15.1741 19.1667 15.8334 19.1667C16.7174 19.1667 17.5653 18.8155 18.1904 18.1904C18.8155 17.5653 19.1667 16.7174 19.1667 15.8334C19.1667 15.1741 18.9712 14.5296 18.6049 13.9814C18.2386 13.4333 17.7181 13.006 17.109 12.7537C16.4999 12.5015 15.8297 12.4354 15.1831 12.5641C14.5364 12.6927 13.9425 13.0102 13.4763 13.4763C13.0102 13.9425 12.6927 14.5364 12.5641 15.183C12.4354 15.8297 12.5015 16.4999 12.7538 17.109C13.006 17.7181 13.4333 18.2386 13.9815 18.6049ZM14.7917 8.95834H13.5417C13.3116 8.95834 13.125 9.14489 13.125 9.37501V10.625C13.125 10.8551 13.3116 11.0417 13.5417 11.0417H14.7917C15.0218 11.0417 15.2084 10.8551 15.2084 10.625V9.37501C15.2084 9.14489 15.0218 8.95834 14.7917 8.95834ZM8.54168 13.125H9.79168C10.0218 13.125 10.2083 13.3116 10.2083 13.5417V14.7917C10.2083 15.0218 10.0218 15.2084 9.79168 15.2084H8.54168C8.31156 15.2084 8.12501 15.0218 8.12501 14.7917V13.5417C8.12501 13.3116 8.31156 13.125 8.54168 13.125ZM3.54167 13.125H4.79167C5.02179 13.125 5.20834 13.3116 5.20834 13.5417V14.7917C5.20834 15.0218 5.02179 15.2084 4.79167 15.2084H3.54167C3.31155 15.2084 3.125 15.0218 3.125 14.7917V13.5417C3.125 13.3116 3.31155 13.125 3.54167 13.125ZM16.9959 14.4958L15.2084 16.2875L14.6708 15.7458C14.5924 15.6674 14.486 15.6233 14.375 15.6233C14.2641 15.6233 14.1576 15.6674 14.0792 15.7458C14.0007 15.8243 13.9566 15.9307 13.9566 16.0417C13.9566 16.1526 14.0007 16.259 14.0792 16.3375L14.9125 17.1708C14.9513 17.2099 14.9973 17.2409 15.0481 17.262C15.0989 17.2832 15.1533 17.2941 15.2084 17.2941C15.2634 17.2941 15.3178 17.2832 15.3686 17.262C15.4194 17.2409 15.4654 17.2099 15.5042 17.1708L17.5875 15.0875C17.666 15.009 17.7101 14.9026 17.7101 14.7917C17.7101 14.6807 17.666 14.5743 17.5875 14.4958C17.5091 14.4174 17.4026 14.3733 17.2917 14.3733C17.1807 14.3733 17.0743 14.4174 16.9959 14.4958Z" fill="#282828"/>
        </svg>
    </span>
    
  </a>
    `;

    listItem.setAttribute("class", "nav-item task-manager-icon");
    navListParent.insertBefore(listItem, navListParent.firstChild);
  }

  if (
    window.isApp &&
    frappe.router.current_route?.[0].toLowerCase() === "print"
  ) {
    requestMobilePrintUI();
  }
});

const requestMobilePrintUI = () => {
  const paths = frappe.router.current_route;
  if (paths?.[0].toLowerCase() === "print" && paths.length >= 3) {
    console.log("Cur Page", cur_page?.page);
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

      const format = $(
        "select[data-fieldname='print_format'],input[data-fieldname='print_format'] "
      )?.[0]?.value;

      const language = $(
        "select[data-fieldname='language'],input[data-fieldname='language'] "
      )?.[0]?.value;

      const letterhead = $(
        "select[data-fieldname='letterhead'],input[data-fieldname='letterhead'] "
      )?.[0]?.value;

      const no_letterhead = letterhead && letterhead !== "" ? "0" : "1";

      const settings = JSON.stringify({});

      // get PDF Doc

      window.nativeInterface.execute("share", {
        mimeType: "application/pdf",
        message: "Invoice Report",
        url: `${
          window.location.origin
        }/api/method/frappe.utils.print_format.download_pdf?doctype=${
          paths[1]
        }&name=${paths[2]}&format=${
          format || "Standard"
        }&no_letterhead=${no_letterhead}&letterhead=${
          letterhead || "No Letterhead"
        }&settings=${settings}&_lang=${language || "en"}`,
        type: "download",
      });
    });
  }
};

window.requestMobilePrintUI = requestMobilePrintUI;

window.parent?.postMessage(
  {
    action: "GET_CSRF_TOKEN_RES",
    data: { csrf: frappe.csrf_token },
  },
  "*"
);

frappe.ui.form.on("User Password", {
  refresh(frm) {
    $(".form-assignments").hide();
    $(".form-attachments").hide();

    // frm.add_custom_button(__(''))
    // $(".form-shared").hide();
    // $(".form-tags").hide();
    // $(".form-sidebar-stats").hide();
    // $(".list-unstyled.sidebar-menu.text-muted").hide();
  },
});
