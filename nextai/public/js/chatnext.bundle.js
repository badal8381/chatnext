import { createApp } from 'vue'
import ChatNext from './ChatNext.vue'
import Chat from 'vue3-beautiful-chat'

class ChatApp {
    constructor({ wrapper, dummy, showAlert }) {
        this.$wrapper = $(wrapper);

        let app = createApp(ChatNext, {});
        app.use(Chat);

        SetVueGlobals(app);
        this.$component = app.mount(this.$wrapper.get(0));
    }
}

frappe.provide("frappe.ui");
frappe.ui.ChatNext = ChatApp;

/** 
 * Created a new div, assigns id, some styling, and then mounts the component
 */
const div = document.createElement('div');
div.id = 'chat-app';

div.style.position = 'absolute';
div.style.zIndex = 9999;

const chatApp = new ChatApp({ wrapper: div });

document.body.appendChild(div);

export default ChatApp;