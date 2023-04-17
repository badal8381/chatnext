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
            addMessageToList({ author: 'SYSTEM', id: 'default', message: incomingMsg ? incomingMsg : 'There is a problem with the System now. Please try again later.', time: new Date().toISOString() });
        };

        this.$component.$watch("messageObject", (value) => {
            if (!value) return;
            frappe.call(
                {
                    method: "nextai.chatapi.chat.send_message_to_server",
                    args: {
                        author: frappe.session.user,
                        message: value.data.text,
                        time: new Date().toISOString(),
                    },
                    callback: function (r) {
                        setDisableTypingIndicator();
                        if (r.message) {
                            const { success, author, message, time, id } = JSON.parse(r.message);
                            if (success) {
                                addMessageToList({ id, author, message, time });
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

        this.$component.$watch('voteObject', (value) => {
            if (!value) return;
            frappe.call(
                {
                    method: "nextai.chatapi.chat.vote_to_response",
                    args: {
                        id: value.id,
                        vote: value.vote,
                    },
                    callback: function (r) {
                        if (r.message) {
                            // This will be done in the future when we will show previous messages
                            const { success } = JSON.parse(r.message);
                            if (success) {
                                // do nothing
                            } else {
                                // do nothing
                            }
                        } else {
                            // do nothing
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