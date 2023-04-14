import { createApp } from 'vue'
import ChatNext from './ChatNext.vue'
import Chat from 'vue3-beautiful-chat'

class ChatApp {
    constructor({ wrapper }) {
        this.$wrapper = $(wrapper);

        let app = createApp(ChatNext, {});
        app.use(Chat);

        SetVueGlobals(app);
        this.$component = app.mount(this.$wrapper.get(0));

        let setDisableTypingIndicator = () => {
            this.$component.setDisableTypingIndicator();
        };

        let addMessageToList = (message) => {
            this.$component.addMessageToList(message);
        };

        let sendErrorMessage = (incomingMsg) => {
            addMessageToList({ author: 'SYSTEM', message: incomingMsg ? incomingMsg : 'There is a problem with the System now. Please try again later.', time: new Date() });
        }

        this.$component.$watch("messageObject", (value) => {
            frappe.call(
                {
                    method: "nextai.chatapi.chat.get_test_message",
                    args: {
                        author: 'Raunak Mandal', // to be replaced by logged in author
                        message: value.data.text,
                        time: new Date(),
                    },
                    callback: function (r) {
                        setDisableTypingIndicator();
                        if (r.message) {
                            const { success, author, message, time } = JSON.parse(r.message);
                            if (success) {
                                addMessageToList({ author, message, time });
                            } else {
                                sendErrorMessage();
                            }
                        } else {
                            sendErrorMessage('Looks like the server is down.');
                        }
                    }
                }
            )
        });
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