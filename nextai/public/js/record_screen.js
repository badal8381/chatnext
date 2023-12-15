
frappe.ui.form.ControlComment = class ControlComment extends frappe.ui.form.ControlComment {
    async make_wrapper() {
        const wrapper = super.make_wrapper();
        const enableScreenRecord = await window.frappe.db.get_single_value('Chatnext Settings', 'enable_screen_record');
        if (enableScreenRecord) {
            this.comment_wrapper.find(".comment-input-header")
            .append(` <button class="btn btn-primary btn-sm mr-2 ml-2" onclick="new record.ScreenRecord()"><svg class="svg-icon" style="width: 1.5rem; height: 1.8rem;vertical-align: middle;fill: currentColor;overflow: hidden;" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path d="M628.9408 209.8176c14.6432 0 28.16 3.6864 40.3456 10.9568 12.288 7.3728 22.016 17.2032 29.3888 29.3888C705.9456 262.4512 709.632 275.8656 709.632 290.6112l0 459.8784c0 22.8352-7.7824 42.8032-23.2448 59.904C670.9248 827.4944 651.776 835.9936 628.9408 835.9936L88.064 835.9936c-22.8352 0-43.2128-8.4992-61.2352-25.7024C8.9088 793.2928 0 773.2224 0 750.4896L0 290.6112c0-22.8352 8.4992-41.984 25.7024-57.4464 17.1008-15.5648 37.9904-23.2448 62.464-23.2448L628.9408 209.92zM670.4128 752.3328 670.4128 288.6656c0-11.4688-3.6864-20.992-11.0592-28.3648C651.8784 252.928 641.6384 249.1392 628.5312 249.1392l-544.768 0c-11.4688 0-21.8112 3.6864-30.8224 11.0592C43.8272 267.6736 39.3216 277.0944 39.3216 288.6656l0 463.6672c0 11.4688 4.9152 21.8112 14.7456 30.8224 9.8304 9.0112 20.5824 13.5168 32.0512 13.5168l544.768 0c11.4688 0 20.8896-4.5056 28.3648-13.5168C666.624 774.144 670.4128 763.904 670.4128 752.3328zM785.8176 416.1536 1024 286.0032l0 471.4496L785.8176 627.3024 785.8176 416.1536zM984.6784 359.6288 825.1392 440.7296l0 162.0992 159.6416 80.9984L984.7808 359.6288z"  /></svg></button>`);      
        }
    
       
        const enableAudioRecord = await window.frappe.db.get_single_value('Chatnext Settings', 'enable_audio_record');
        if (enableAudioRecord) {
            const AudioImage = "/home/sufiyan/frappe-bench/apps/nextai/nextai/public/assets/icons/audio-18-64.svg";
          this.comment_wrapper.find(".comment-input-header")
            .append(`<button class="btn btn-primary btn-sm " onclick="new record.AudioRecord()"><svg class="svg-icon" style="width: 1.5rem; height: 1.8rem;vertical-align: middle;fill: currentColor;overflow: hidden;" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path d="M512 658.286a201.143 201.143 0 0 0 201.143-201.143V256a201.143 201.143 0 0 0-402.286 0v201.143A201.143 201.143 0 0 0 512 658.286zM365.714 256a146.286 146.286 0 0 1 292.572 0v201.143a146.286 146.286 0 0 1-292.572 0z"  /><path d="M841.143 475.429a27.429 27.429 0 0 0-54.857 0 256 256 0 0 1-256 256h-36.572a256 256 0 0 1-256-256 27.429 27.429 0 0 0-54.857 0 310.857 310.857 0 0 0 301.714 310.857V932.57H365.714a27.429 27.429 0 0 0 0 54.858h292.572a27.429 27.429 0 0 0 0-54.858H539.429V786.286a310.857 310.857 0 0 0 301.714-310.857z"  /></svg></button>`);
           
        }
       
        return wrapper;
    }
};


frappe.provide("record");

record.chunks = [];
record.blob = null;
record.blobURL = null;

record.audioChunks = [];
record.audioBlob = null;
record.audioBlobURL = null;

record.ScreenRecord = class ScreenRecord {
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
                        window.open(record.blobURL, "_blank");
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

                        record.chunks = [];
                        record.blob = null;
                        record.blobURL = null;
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
        if (record.blob) {
            frappe.show_alert({
                indicator: "yellow",
                message: __("Saving recording. Please wait..."),
            });
            try {
                const fileResponse = await record.UploadFile(record.blob);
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

        record.chunks = [];
        record.blob = null;
        record.blobURL = null;

        this.maxFileSizeInBytes = frappe.boot.record_max_file_size * 1024 * 1024;
        this.sizeWarning = (frappe.boot.record_max_file_size / 4) * 1024 * 1024;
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
            record.chunks = [];
            this.mixedStream = new MediaStream([...this.stream.getTracks(), ...this.audio.getTracks()]);
            this.recorder = new MediaRecorder(this.mixedStream);
            this.recorder.ondataavailable = (e) => {
                record.chunks.push(e.data);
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
        const totalSize = record.chunks.reduce((acc, chunk) => acc + chunk.size, 0);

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
        record.blob = new Blob(record.chunks, { type: 'video/mp4' });
        record.blobURL = URL.createObjectURL(record.blob);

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





record.AudioRecord = class AudioRecord {
    constructor() {
        this.init_config();
        this.setup_dialog();
        this.dialog.show();
        this.startAudioRecording();
    }

    setup_dialog() {
        this.dialog = new frappe.ui.Dialog({
            title: __("Record Audio"),
            size: "medium",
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
                    label: __("Audio Recording")
                },
                {
                    fieldname: "record_audio",
                    label: __("Start Audio Recording"),
                    fieldtype: "Button",
                    click: () => {
                        if (this.audioRecorder && this.audioRecorder.state == "recording") {
                            this.stopAudioRecording();
                        } else {
                            this.startAudioRecording();
                        }
                    }
                },
                { fieldtype: "Column Break" },
                {
                    fieldname: "view_audio",
                    label: __("View Audio"),
                    fieldtype: "Button",
                    hidden: 1,
                    click: () => {

                        const audioContainer = this.dialog.get_field("view_audio").$wrapper;
                        const audioElement = document.createElement("audio");

                        audioElement.controls = true;
                        audioElement.src = record.audioBlobURL;


                        audioContainer.empty().append(audioElement);


                        audioContainer.show();
                    }
                },
                {
                    fieldname: "clear_audio",
                    label: __("Re-Record"),
                    fieldtype: "Button",
                    hidden: 1,
                    click: () => {

                        frappe.confirm(
                            __("Are you sure you want to re-record the audio?"),
                            () => {
                                // User clicked "Yes"
                                this.startAudioRecording()
                                record.audioChunks = [];
                                record.audioBlob = null;
                                record.audioBlobURL = null;
                                this.dialog.set_df_property("record_audio", "hidden", "0");
                                this.dialog.set_df_property("record_audio", "label", "Start Audio Recording");
                                this.dialog.set_df_property("view_audio", "hidden", 1);
                                this.dialog.set_df_property("clear_audio", "hidden", 1);

                                frappe.show_alert({
                                    indicator: "green",
                                    message: __("Audio recording has started. Please click on 'Stop Audio Recording' once you are done."),
                                });

                            },
                            () => {
                                // User clicked "No"
                                // Do nothing or add additional logic if needed
                            }
                        );
                    }
                }
            ],
            primary_action_label: __("Save"),
            primary_action: (values) => {
                if (this.audioRecorder && this.audioRecorder.state == "recording") {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Please stop the audio recording before saving.")
                    });
                    return;
                }
                this.raise_audio_ticket(values);
            },
            secondary_action_label: __("Cancel"),
            secondary_action: () => {
                if (this.audioRecorder && this.audioRecorder.state == "recording") {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Please stop the audio recording before cancelling.")
                    });
                    return;
                }
                this.dialog.hide();
            }
        });

        this.dialog.$wrapper.find(".modal-dialog").css("z-index", 1);
        this.dialog.get_minimize_btn().addClass("pr-3");
    }

    setAudioIndicator(indicator) {
        this.dialog.header
            .find(".indicator")
            .css({ width: "1rem", height: '1rem' })
            .removeClass()
            .addClass("indicator " + (indicator || "hidden"));
    }

    async raise_audio_ticket(values) {
        console.log(this.inUpload, "isupload");
        if (this.inUpload) return;

        this.inUpload = true;

        if (record.audioBlob) {
            frappe.show_alert({
                indicator: "yellow",
                message: __("Saving audio recording. Please wait..."),
            });
            try {
                const fileResponse = await record.UploadFile(record.audioBlob);
                const fileUrl = fileResponse.message.file_url;

                if (fileUrl) {
                    frappe.call({
                        method: 'nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.update_comment',
                        args: {
                            doctype: window.cur_frm.doctype,
                            docname: window.cur_frm.docname,
                            comment: `<div style="padding:8px; background:white; border-radius:8px; border:1px solid #EEEEEE;">
                            <div style="display:flex; align-items:flex-start;">
                              ${window.cur_frm.doctype}, ${window.cur_frm.docname}, ${new Date().toLocaleString()}
                            </div>
                            <audio controls><source src="${fileUrl}" type="audio/mp3">
                              Your browser does not support the audio tag.</audio>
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
                    frappe.show_alert({
                        indicator: "green",
                        message: __("Audio recording has been saved successfully."),
                    });
                    this.dialog.hide();
                } else {
                    frappe.show_alert({
                        indicator: "red",
                        message: __("Error saving audio recording. Please try again."),
                    });
                }
            } catch (error) {
                frappe.show_alert({
                    indicator: "red",
                    message: __("Error saving audio recording. Please try again."),
                });
                console.error(error);
            }
        }

        this.inUpload = false;
    }

    init_config() {
        this.audioStream = null;
        this.audioRecorder = null;
        this.inUpload = false;

        record.audioChunks = [];
        record.audioBlob = null;
        record.audioBlobURL = null;

        this.maxFileSizeInBytes = frappe.boot.record_max_file_size * 1024 * 1024;
        this.sizeWarning = (frappe.boot.record_max_file_size / 4) * 1024 * 1024;
        this.nextWarningSize = this.sizeWarning;
    }

    async setupAudioStream() {
        try {
            this.audioStream = await navigator.mediaDevices.getUserMedia({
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

    async startAudioRecording() {
        await this.setupAudioStream();

        if (this.audioStream) {
            record.audioChunks = [];
            this.audioRecorder = new MediaRecorder(this.audioStream);
            this.audioRecorder.ondataavailable = (e) => {
                record.audioChunks.push(e.data);
                this.checkAudioFileSize();
            };
            this.audioRecorder.onstop = this.handleAudioStop;
            this.audioRecorder.start(1000);
            console.log('Audio recording started');

            this.setAudioIndicator("spinner-grow text-danger align-self-center mr-2");
            this.dialog.set_df_property("record_audio", "label", "Stop Audio Recording");
            this.dialog.set_df_property("view_audio", "hidden", 1);
            this.dialog.set_df_property("clear_audio", "hidden", 1);
            frappe.show_alert({
                indicator: "green",
                message: __("Audio recording has started. Please click on 'Stop Audio Recording' once you are done."),
            });
        } else {
            console.warn('No audio stream available.');
            frappe.show_alert({
                indicator: "red",
                message: __("Error starting audio recording. Please try again."),
            });
        }
    }

    stopAudioRecording() {
        this.audioRecorder.stop();
        this.setAudioIndicator();
        this.dialog.set_df_property("record_audio", "label", "Start Audio Recording");
        this.dialog.set_df_property("record_audio", "hidden", 1);
        this.dialog.set_df_property("view_audio", "hidden", 0);
        this.dialog.set_df_property("clear_audio", "hidden", 0);
        frappe.show_alert({
            indicator: "green",
            message: __("Audio recording has stopped. Please click on 'View Audio' to listen to the recording."),
        });
    }

    checkAudioFileSize() {
        const totalSize = record.audioChunks.reduce((acc, audioChunks) => acc + audioChunks.size, 0);

        if (totalSize >= this.maxFileSizeInBytes) {
            frappe.show_alert({
                indicator: "red",
                message: __("Audio recording size has exceeded the maximum allowed size. Recording has been stopped."),
            });
            this.stopAudioRecording();
            return;
        }

        if (totalSize >= this.nextWarningSize) {
            frappe.show_alert({
                indicator: "yellow",
                message: __("Audio recording size has exceeded ${(totalSize / (1024 * 1024)).toFixed(1)}MB."),
            });
            this.nextWarningSize += this.sizeWarning;
        }
    }

    handleAudioStop(e) {
        record.audioBlob = new Blob(record.audioChunks, { type: 'audio/mp3' });
        record.audioBlobURL = URL.createObjectURL(record.audioBlob);

        this.audioStream && this.audioStream.getTracks().forEach((track) => track.stop());

        console.log('Audio recording stopped');
    }
};



record.UploadFile = async function (blob) {
    const formData = new FormData();
    formData.append('file', blob, 'recording.mp4');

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

