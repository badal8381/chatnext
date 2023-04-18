import { createApp } from 'vue'
import HelloWorld from './HelloWorld.vue'

class HelloWorldAPP {
    constructor({ wrapper }) {
        this.$wrapper = $(wrapper);

        let app = createApp(HelloWorld, {});

        // SetVueGlobals(app);
        this.$component = app.mount(this.$wrapper.get(0));
    }
}

frappe.provide("frappe.ui");
frappe.ui.hello = HelloWorldAPP;

/** 
 * Created a new div, assigns id, some styling, and then mounts the component
 */
const div = document.createElement('div');
div.id = 'chat-app';

div.style.position = 'absolute';
div.style.zIndex = 9999;

const helloWorld = new HelloWorldAPP({ wrapper: div });

document.body.appendChild(div);

export default HelloWorldAPP;