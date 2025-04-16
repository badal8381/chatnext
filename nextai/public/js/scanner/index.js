frappe.provide("frappe.ui");

frappe.ui.Scanner.prototype.start_scan = function () {
        if (!window.isApp) {
            if (!this.handler) {
                this.handler = new Html5Qrcode(this.scan_area_id); // eslint-disable-line
            }
            this.handler
                .start(
                    {facingMode: "environment"},
                    {fps: 10, qrbox: 250},
                    (decodedText, decodedResult) => {
                        if (this.options.on_scan) {
                            console.log(decodedResult)
                            try {
                                this.options.on_scan(decodedResult);
                            } catch (error) {
                                console.error(error); // eslint-disable-line
                            }
                        }
                        if (!this.options.multiple) {
                            this.stop_scan();
                            this.hide_dialog();
                        }
                    },
                    (errorMessage) => {
                        // eslint-disable-line
                        // parse error, ignore it.
                    }
                )
                .catch((err) => {
                    this.is_alive = false;
                    this.hide_dialog();
                    console.error(err); // eslint-disable-line
                });
        }
        if (!!window.isApp) {
            nativeInterface.execute('openWebViewScanner').then(({data})=>{
                /**
                 * {
                 * "decodedText": "1234567890128",
                 * "result": {
                 * "text": "1234567890128",
                 * "format": {
                 * "format": 0,
                 * "formatName": "QR_CODE"
                 * }
                 * }
                 * }
                 */
                if (this.options.on_scan) {
                    try {
                        this.options.on_scan({
                            decodedText: data,
                            result: {
                                text: data,
                                format: {
                                    format: 0,
                                    formatName: "QR_CODE"
                                }
                            }
                        });
                    } catch (e) {
                        console.error(e)
                    }
                }
                this.hide_dialog();
            })
        }
        this.is_alive = true;
    };
