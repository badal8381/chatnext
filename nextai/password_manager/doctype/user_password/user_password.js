// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

/**
 * Change Button to success and back to normal in specific time (ms)
 */
const successStyle = (
  el,
  {
    time = 1500,
    disabled = true,
    text = "Copied!",
    normalizeText = "Copy Username",
  }
) => {
  el.disabled = disabled;
  el.innerText = text;
  el.style.backgroundColor = "#28a745";
  el.style.color = "#ffffff";
  setTimeout(() => {
    el.disabled = !disabled;
    el.innerText = normalizeText;
    el.style.backgroundColor = "white";
    el.style.color = "black";
  }, time);
};

/**
 *
 * @param {string} text String to be copied
 */
const copyToClipboard = async (text) => {
  if (
    navigator?.clipboard?.writeText &&
    typeof navigator.clipboard.writeText === "function"
  ) {
    return await navigator.clipboard.writeText(text);
  } else {
    return document.execCommand("copy", true, text);
  }
};

const addComment = async (doc, { comment = "viewed password" }) => {
  return new Promise((resolve, rej) => {
    frappe
      .call({
        doc,
        method: "add_comment",
        args: {
          text: `User: ${frappe.user.name} ${comment}`,
          comment_type: "Info",
        },
      })
      .then((res) => setTimeout(() => resolve(res), 200))
      .catch(rej);
  });
};

frappe.ui.form.on("User Password", {
  load: () => {
    $(".form-assignments").hide();
    $(".form-attachments").hide();
  },
  refresh: (frm) => {
    $(".form-assignments").hide();
    $(".form-attachments").hide();

    if (frappe.user.name !== frm.doc.owner) {
      const showButton = $("div[data-fieldname='show_password']")?.[0];
      const cpUserBtn = $("div[data-fieldname='copy_user']")?.[0];
      const cpPassBtn = $("div[data-fieldname='copy_pass']")?.[0];
      const password = $("input[data-fieldname='domain']")?.[0];
      const username = $("input[data-fieldname='username']")?.[0];
      const domain = $("input[data-fieldname='password']")?.[0];

      // Remove Show Password button if doc is not shared with the user
      const sharedWith = frm.get_docinfo?.()?.shared;
      if (!sharedWith.map((d) => d.user).includes(frappe.user.name)) {
        showButton?.remove();
        cpPassBtn?.remove();
        cpUserBtn?.remove();
      }

      if (password) password.disabled = true;

      if (username) username.disabled = true;

      if (domain) domain.disabled = true;
    }
  },
  show_password: (frm) => {
    const sharedWith = frm.get_docinfo?.()?.shared;

    if (
      sharedWith.map((d) => d.user).includes(frappe.user.name) ||
      frappe.user.name === frm.doc.owner
    ) {
      const button = $("button[data-fieldname='show_password']")?.[0];
      if (button.innerText === "Show Password") {
        button.disabled = true;
        frappe
          .call({
            method: "nextai.passwords_manager_api.get_password",
            type: "GET",
            args: { name: frm.selected_doc.name },
          })
          .then(async (res) => {
            if (res.success) {
              await addComment(frm.doc, {})
                .then(() => {
                  setTimeout(async () => {
                    const password = $("input[data-fieldname='password']")?.[0];
                    if (password) {
                      password.type = "text";
                      button.innerText = "Hide Password";
                      password.value = res.data.password;
                    } else {
                      const passwordField = $(
                        '[data-fieldname="password"]'
                      )?.[0];
                      if (passwordField) {
                        const textDiv = $(
                          "div>div.control-input-wrapper>div.control-value",
                          passwordField
                        )?.[0];
                        if (textDiv) {
                          textDiv.innerHTML = res.data.password;
                          button.innerText = "Hide Password";
                        }
                      }
                    }
                  }, 1000);
                })
                .finally(() => {
                  button.disabled = false;
                });
            } else {
              button.disabled = false;
            }
          })
          .catch(() => {
            button.disabled = false;
          });
      } else {
        const password = $("input[data-fieldname='password']")?.[0];
        if (password) {
          password.type = "password";
        } else {
          const passwordField = $('[data-fieldname="password"]')?.[0];
          if (passwordField) {
            const textDiv = $(
              "div>div.control-input-wrapper>div.control-value",
              passwordField
            )?.[0];
            if (textDiv) {
              textDiv.innerHTML = "*".repeat(textDiv.innerHTML.length);
            }
          }
        }

        button.innerText = "Show Password";
      }
    }
  },
  copy_user: (frm) => {
    const sharedWith = frm.get_docinfo?.()?.shared;

    if (
      sharedWith.map((d) => d.user).includes(frappe.user.name) ||
      frappe.user.name === frm.doc.owner
    ) {
      const button = $("button[data-fieldname='copy_user']")?.[0];
      if (button.innerText === "Copy Username") {
        const username = $("input[data-fieldname='username']")?.[0];
        if (username?.value) {
          successStyle(button, { normalizeText: "Copy Username" });
          copyToClipboard(username.value).then(() => {
            setTimeout(
              () => addComment(frm.doc, { comment: "copied username" }),
              1600
            );
          });
        } else {
          const userField = $('[data-fieldname="username"]')?.[0];
          if (userField) {
            const textDiv = $(
              "div>div.control-input-wrapper>div.control-value",
              userField
            )?.[0];
            if (textDiv) {
              successStyle(button, { normalizeText: "Copy Username" });
              copyToClipboard(userField.innerText).then(() => {
                setTimeout(
                  () => addComment(frm.doc, { comment: "copied username" }),
                  1600
                );
              });
            }
          }
        }
      }
    }
  },
  copy_pass: (frm) => {
    const sharedWith = frm.get_docinfo?.()?.shared;

    if (
      sharedWith.map((d) => d.user).includes(frappe.user.name) ||
      frappe.user.name === frm.doc.owner
    ) {
      const button = $("button[data-fieldname='copy_pass']")?.[0];
      if (button.innerText === "Copy Password") {
        frappe
          .call({
            method: "nextai.passwords_manager_api.get_password",
            type: "GET",
            args: { name: frm.selected_doc.name },
          })
          .then(async (res) => {
            if (res.success) {
              await addComment(frm.doc, { comment: "Copied password" }).then(
                () => {
                  setTimeout(async () => {
                    const password = $("input[data-fieldname='password']")?.[0];
                    if (password?.value) {
                      successStyle(button, { normalizeText: "Copy Password" });
                      copyToClipboard(res.data.password);
                    } else {
                      const passwordField = $(
                        '[data-fieldname="password"]'
                      )?.[0];
                      if (passwordField) {
                        const textDiv = $(
                          "div>div.control-input-wrapper>div.control-value",
                          passwordField
                        )?.[0];
                        if (textDiv) {
                          successStyle(button, {
                            normalizeText: "Copy Password",
                          });
                          copyToClipboard(res.data.password);
                        }
                      }
                    }
                  }, 1000);
                }
              );
            }
          });
      }
    }
  },
});
