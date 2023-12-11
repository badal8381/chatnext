frappe.ui.form.ControlComment = class ControlComment extends frappe.ui.form.ControlComment {
    async make_wrapper() {
        const wrapper = super.make_wrapper();
        const enableScreenRecord = await window.frappe.db.get_single_value('Chatnext Settings', 'enable_screen_record');
        if (enableScreenRecord) {
            this.comment_wrapper.find(".comment-input-header")
                .append(`<button class="btn btn-primary btn-sm" onclick="new genie.SupportTicket()">Record</button>`);
        }

        return wrapper;
    }
};



frappe.provide("genie");

genie.chunks = [];
genie.blob = null;
genie.blobURL = null;

genie.SupportTicket = class SupportTicket {
    constructor() {
        this.init_config();
        this.setup_dialog();
        this.dialog.show();
        this.startRecording()
    }

    setup_dialog() {
        this.dialog = new frappe.ui.Dialog({
            title: __("Record"),
            size: "large",
            minimizable: true,
            static: true,
            fields: [
                {
                    fieldname: "record_title",
                    label: __("Title"),
                    fieldtype: "Data",
                    reqd: 1,
                    default: `${window.cur_frm.doctype}, ${window.cur_frm.docname}, ${new Date().toLocaleString()}`
                },
                {
                    fieldname: "record_description",
                    label: __("Description"),
                    fieldtype: "Text Editor",
                },
                {
                    fieldtype: "Section Break",
                    label: __("Screen Recording")
                },
                {
                    fieldname: "record_screen",
                    label: __("Start Recording"),
                    fieldtype: "Button",
                    click: () => {
                        if (this.recorder && this.recorder.state == "recording") {
                            this.stopRecording();
                        }
                        else {
                            this.startRecording()
                        }
                    }
                },
                { fieldtype: "Column Break" },
                {
                    fieldname: "view_recording",
                    label: __("View Recording"),
                    fieldtype: "Button",
                    hidden: 1,
                    click: () => {
                        window.open(genie.blobURL, "_blank");
                    }
                },
                {
                    fieldname: "clear_recording",
                    label: __("Clear Recording"),
                    fieldtype: "Button",
                    hidden: 1,
                    click: () => {
                        if (this.recorder && this.recorder.state == "recording") {
                            frappe.show_alert({
                                indicator: "red",
                                message: __("Please stop the recording before clearing.")
                            });
                            return;
                        }

                        genie.chunks = [];
                        genie.blob = null;
                        genie.blobURL = null;
                        this.dialog.set_df_property("record_screen", "hidden", 0);
                        this.dialog.set_df_property("record_screen", "label", "Start Recording")
                        this.dialog.set_df_property("view_recording", "hidden", 1);
                        this.dialog.set_df_property("clear_recording", "hidden", 1);

                        frappe.show_alert({
                            indicator: "green",
                            message: __("Screen recording has been cleared.")
                        });
                    }
                }
            ],
            primary_action_label: __("Save"),
            primary_action: (values) => {
                if (this.recorder && this.recorder.state == "recording") {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Please stop the recording before saving.")
                    });
                    return;
                }
                this.raise_ticket(values);
            },
            secondary_action_label: __("Cancel"),
            secondary_action: () => {
                if (this.recorder && this.recorder.state == "recording") {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Please stop the recording before cancelling.")
                    });
                    return;
                }
                this.dialog.hide();
            }
        });

        this.dialog.$wrapper.find(".modal-dialog").css("z-index", 1);
        this.dialog.get_minimize_btn().addClass("pr-3");
    }

    setIndicator(indicator) {
        this.dialog.header
            .find(".indicator")
            .css({ width: "1rem", height: '1rem' })
            .removeClass()
            .addClass("indicator " + (indicator || "hidden"));
    }

    async raise_ticket(values) {
        console.log(this.inUpload, "isupload");
        if (this.inUpload) return;

        this.inUpload = true;
        let screen_recording = null;
        if (genie.blob) {
            frappe.show_alert({
                indicator: "yellow",
                message: __("Saving recording. Please wait..."),
            });
            try {
                const fileResponse = await genie.UploadFile(genie.blob);
                const fileUrl = fileResponse.message.file_url
                if (fileUrl) {
                    frappe.call({
                        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.update_comment',
                        args: {
                            doctype: window.cur_frm.doctype,
                            docname: window.cur_frm.docname,
                            comment: `
                      <div style="padding:8px; background:white; border-radius:8px; border:1px solid #EEEEEE;">
                      <div style="display:flex; align-items:flex-start;">
                        ${window.cur_frm.doctype}, ${window.cur_frm.docname}, ${new Date().toLocaleString()}
                      </div>
                      <video width="320" height="240" src="${fileUrl}" controls/>
                      </div>`,
                        },
                        callback: (response) => {
                            if (!response.exc && response.message) {
                                console.log(response.message.file_url);
                            } else {
                                console.log(response.exc || 'Error uploading file.');
                            }
                        },
                    });
                    frappe.call({
                        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.create_communication_video',
                        args: {
                            video_link: fileUrl,
                            reference_doctype: window.cur_frm.doctype,
                            reference_docname: window.cur_frm.docname,
                        },
                        callback: (response) => {
                            if (!response.exc && response.message) {
                                console.log('Communication Video created:', response.message);
                            } else {
                                console.error(response.exc || 'Error creating Communication Video.');
                            }
                        },
                    });
                    frappe.show_alert({
                        indicator: "green",
                        message: __("Screen recording has been saved successfully."),
                    });
                    this.dialog.hide();
                } else {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Error saving recording. Please try again."),
                    });
                }
            } catch (error) {
                frappe.show_alert({
                    indicator: "red",
                    message: __("Error saving recording. Please try again."),
                });
                console.error(error);
            }
        }
        this.inUpload = false;
    }

    init_config() {
        this.stream = null;
        this.audio = null;
        this.mixedStream = null;
        this.recorder = null;
        this.recordedVideo = null;
        this.inUpload = false;

        genie.chunks = [];
        genie.blob = null;
        genie.blobURL = null;

        this.maxFileSizeInBytes = frappe.boot.genie_max_file_size * 1024 * 1024;
        this.sizeWarning = (frappe.boot.genie_max_file_size / 4) * 1024 * 1024;
        this.nextWarningSize = this.sizeWarning;
    }

    async setupStream() {
        try {
            this.stream = await navigator.mediaDevices.getDisplayMedia({
                video: true,
            });

            this.audio = await navigator.mediaDevices.getUserMedia({
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    sampleRate: 44100,
                },
            });
        } catch (err) {
            console.error(err);
        }
    }

    async startRecording() {
        await this.setupStream();

        if (this.stream && this.audio) {
            genie.chunks = [];
            this.mixedStream = new MediaStream([...this.stream.getTracks(), ...this.audio.getTracks()]);
            this.recorder = new MediaRecorder(this.mixedStream);
            this.recorder.ondataavailable = (e) => {
                genie.chunks.push(e.data);
                this.checkFileSize();
            };
            this.recorder.onstop = this.handleStop;
            this.recorder.start(1000);
            console.log('Recording started');

            this.setIndicator("spinner-grow text-danger align-self-center mr-2");
            this.dialog.set_df_property("record_screen", "label", "Stop Recording");
            this.dialog.set_df_property("view_recording", "hidden", 1);
            this.dialog.set_df_property("clear_recording", "hidden", 1);
            frappe.show_alert({
                indicator: "green",
                message: __(
                    `Screen recording has started. Please click on "Stop Recording" once you are done.`
                ),
            });
        } else {
            console.warn('No stream available.');
            frappe.show_alert({
                indicator: "red",
                message: __("Error starting screen recording. Please try again."),
            });
        }
    }

    stopRecording() {
        this.recorder.stop();
        this.setIndicator();
        this.dialog.set_df_property("record_screen", "label", "Start Recording");
        this.dialog.set_df_property("record_screen", "hidden", 1);
        this.dialog.set_df_property("view_recording", "hidden", 0);
        this.dialog.set_df_property("clear_recording", "hidden", 0);
        frappe.show_alert({
            indicator: "green",
            message: __(
                `Screen recording has stopped. Please click on "View Recording" to view the recording.`
            ),
        });
    }

    checkFileSize() {
        const totalSize = genie.chunks.reduce((acc, chunk) => acc + chunk.size, 0);

        if (totalSize >= this.maxFileSizeInBytes) {
            frappe.show_alert({
                indicator: "red",
                message: __(
                    "Screen recording size has exceeded the maximum allowed size. Recording has been stopped."
                ),
            });
            this.stopRecording();
            return;
        }

        if (totalSize >= this.nextWarningSize) {
            frappe.show_alert({
                indicator: "yellow",
                message: __(
                    `Screen recording size has exceeded ${(totalSize / (1024 * 1024)).toFixed(1)}MB.`
                ),
            });
            this.nextWarningSize += this.sizeWarning;
        }
    }

    handleStop(e) {
        genie.blob = new Blob(genie.chunks, { type: 'video/mp4' });
        genie.blobURL = URL.createObjectURL(genie.blob);

        this.stream.getTracks().forEach((track) => track.stop());
        this.audio && this.audio.getTracks().forEach((track) => track.stop());

        console.log('Recording stopped');
    }

    blobToBase64(blob) {
        return new Promise((resolve, _) => {
            let reader = new FileReader();
            reader.onloadend = function () {
                let dataUrl = reader.result;
                let base64 = dataUrl.split(',')[1];
                resolve(base64);
            };
            reader.readAsDataURL(blob);
        });
    }
};


genie.UploadFile = async function (blob) {
    const formData = new FormData();
    formData.append('file', blob, 'screen_recording.mp4');

    const myHeaders = new Headers();
    myHeaders.append(
        "X-Frappe-CSRF-Token",
        window?.frappe?.csrf_token ?? "None"
    );

    return fetch("/api/method/upload_file", {
        method: "POST",
        headers: myHeaders,
        body: formData,
    }).then((res) => {
        return res.json();
    });
};