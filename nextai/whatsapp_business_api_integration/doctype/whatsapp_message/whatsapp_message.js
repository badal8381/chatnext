// Copyright (c) 2023, Hybrowlabs Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("WhatsApp Message", {
    refresh: function (frm) {
        if (!frm.doc.id) {
            const btn = frm.add_custom_button("Send Message", () => {
                frm
                    .call({
                        doc: frm.doc,
                        method: "send",
                        btn,
                    })
                    .then((m) => frm.refresh());
            });
        }
        frm.add_custom_button(__("Generate OCR"), function () {
            let uploader = new frappe.ui.FileUploader({
                on_success: async (data) => {
                    const image = await fetch(data.file_url);
                    const imageData = await image.blob();

                    function blobToBase64(blob) {
                        return new Promise((resolve, _) => {
                            const reader = new FileReader();
                            reader.onloadend = () => resolve(reader.result);
                            reader.readAsDataURL(blob);
                        });
                    }

                    const base64Image = await blobToBase64(imageData);
                    var myHeaders = new Headers();
                    myHeaders.append("Content-Type", "application/json");

                    const raw = JSON.stringify({
                        docName: frm.doctype,
                        file: base64Image,
                    });
                    var requestOptions = {
                        method: "POST",
                        headers: myHeaders,
                        body: raw,
                        redirect: "follow",
                    };

                    fetch(
                        "https://chatnext.hybrowlabs.com/api/method/chatnext_core.chatnext_core.doctype.ocr.api.create_ocr_request",
                        requestOptions
                    )
                        .then((response) => response.text())

                        .catch((error) => console.log("error", error));
                },
            });
        });

        if (
            frm.doc.type === "Incoming" &&
            ["Image", "Video", "Audio", "Document"].includes(frm.doc.message_type) &&
            !frm.doc.media_file
        ) {
            const btn = frm.add_custom_button("Download Attachment File", () => {
                frm
                    .call({
                        doc: frm.doc,
                        method: "download_media",
                        btn,
                    })
                    .then((data) => {
                        const file = data.message;
                        frm.refresh();
                        frappe.msgprint({
                            title: "Attachment downloaded successfully.",
                            message: `Attachment File: <a href="${file.file_url}" target="_blank">${file.file_name}</a>`,
                            indicator: "green",
                        });
                    });
            });
        }

        if (frm.doc.preview_html) {
            let wrapper = frm.get_field("preview_html_rendered").$wrapper;
            wrapper.html(frm.doc.preview_html);
        }

        if (
            frm.doc.type === "Outgoing" &&
            frm.doc.media_file &&
            !frm.doc.media_uploaded
        ) {
            const btn = frm.add_custom_button("Upload Attachment File", () => {
                frm
                    .call({
                        doc: frm.doc,
                        method: "upload_media",
                        btn,
                    })
                    .then(() => {
                        frm.refresh();
                        frappe.msgprint({
                            title: "Attachment uploaded successfully.",
                            message: "You can send this message now!",
                            indicator: "green",
                        });
                    });
            });
        }

        if (frm.doc.type === "Incoming" && frm.doc.status !== "Marked As Seen") {
            const btn = frm.add_custom_button("Mark As Seen", () => {
                frm
                    .call({
                        doc: frm.doc,
                        method: "mark_as_seen",
                        btn,
                    })
                    .then(() => frm.refresh());
            });
        }
    },
});

frappe.listview_settings["Whatsapp Message"] = {
    onload(listview) {
        // your code here
    },
};
