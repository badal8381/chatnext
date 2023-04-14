<script setup>
import { ref } from 'vue';

// List of participants in the Chat. Usually the current user and the chatbot
const participants = ref([
    {
        id: 'SYSTEM',
        name: 'Chat Bot',
        imageUrl: 'https://cdn-icons-png.flaticon.com/512/2040/2040946.png'
    }
]);

// TODO: Will be replaced by our logo
const titleImageUrl = ref('https://cdn-icons-png.flaticon.com/512/2040/2040946.png');

// TODO: Will be replaced later with real data
const messageList = ref([
    { type: 'text', author: `me`, data: { text: `Say yes!`, time: new Date() } },
    { type: 'text', author: `SYSTEM`, data: { text: `No.`, time: new Date() } },
    {
        type: 'text', sub: 'table', author: `SYSTEM`, data: {
            text: '',
            columns: [
                { title: 'Title', field: 'title' },
                { title: 'Author', field: 'author' },
                { title: 'Year', field: 'year', type: 'numeric' },
            ],
            rows: [
                { title: 'Mehmet', author: 'Baran', year: 1987 },
                { title: 'Zerya Betül', author: 'Baran', year: 2017 },
            ],
            time: new Date()
        }
    },
    { type: 'system', id: 'SYSTEM', data: { text: 'User Keyloggers Changed', time: new Date() } },
]);

const isChatOpen = ref(false);
const showTypingIndicator = ref('');

// TODO: Default stuff: to be replaced later
const colors = ref({
    header: {
        bg: '#4e8cff',
        text: '#ffffff'
    },
    launcher: {
        bg: '#4e8cff'
    },
    messageList: {
        bg: '#ffffff'
    },
    sentMessage: {
        bg: '#4e8cff',
        text: '#ffffff'
    },
    receivedMessage: {
        bg: '#eaeaea',
        text: '#222222'
    },
    userInput: {
        bg: '#f4f7f9',
        text: '#565867'
    }
});
const alwaysScrollToBottom = ref(true);
const messageStyling = ref(true);

// The controller listens to the messageList and does the API call
let messageObject = ref({});
const onMessageWasSent = (message) => {
    messageObject.value = message;
    messageList.value = [...messageList.value, message]

    setTimeout(() => {
        showTypingIndicator.value = 'true';
    }, 500);
}

const openChat = () => {
    isChatOpen.value = true;
};
const closeChat = () => {
    isChatOpen.value = false;
};

// These are exposed method, being used by controller
const setDisableTypingIndicator = () => {
    showTypingIndicator.value = '';
};

const addMessageToList = (message) => {
    messageList.value = [...messageList.value,
    {
        type: 'text', author: message.author, data: { text: message.message, time: new Date(message.time) }
    },
    ]
};

defineExpose({
    setDisableTypingIndicator,
    addMessageToList
});

</script>

<template>
    <!-- Default stuff provided by the library. Customizable, will be changed -->
    <beautiful-chat :participants="participants" :titleImageUrl="titleImageUrl" :onMessageWasSent="onMessageWasSent"
        :messageList="messageList" :isOpen="isChatOpen" :close="closeChat" :open="openChat" :showFile="true"
        :showTypingIndicator="showTypingIndicator" :showLauncher="true" :showCloseButton="true" :colors="colors"
        :alwaysScrollToBottom="alwaysScrollToBottom" :disableUserListToggle="true" :messageStyling="messageStyling">

        <!-- Text that appears on the Chat Header -->
        <template v-slot:header>
            ChatNext
        </template>

        <!-- Allows us to use the Toolbox panel, i.e Emojis -->
        <template v-slot:text-message-toolbox="message">
            <button v-if="!message.me && message.message.type === 'text'">
                👍
            </button>
            <button v-if="!message.me && message.message.type === 'text'">
                👎
            </button>
        </template>

        <!-- Main Message body, more Customization will be done -->
        <template v-slot:text-message-body="message">
            <div v-if="message.message.sub !== 'text'" class="sc-message--text-content" v-html="message.message.data.text">
            </div>
            <div v-if="message.message.sub === 'table'">
                <table>
                    <thead>
                        <tr>
                            <th v-for="header in message.message.data.columns" :key="header">{{ header.title }}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="row in message.message.data.rows" :key="row">
                            <td v-for="cell in row" :key="cell">{{ cell }}</td>
                        </tr>
                    </tbody>

                </table>
            </div>
            <p v-if="message.message.data.time">{{ message.message.data.time }}</p>
        </template>

        <!-- Support/System messages -->
        <template v-slot:system-message-body="{ message }">{{ message.text }} </template>
    </beautiful-chat>
</template>

<style>
.text-center {
    text-align: center;
}

.colors a {
    color: #fff;
    text-decoration: none;
    padding: 4px 10px;
    border-radius: 10px;
}

.toggle a {
    text-decoration: none;
}

.messageStyling {
    font-size: small;
}

/* Custom Style */
.sc-header--img {
    height: 50px !important;
    border-radius: 0 !important;
    padding: 0 !important;
}

.sc-header--title.enabled:hover {
    box-shadow: none !important;
}

.sc-header--close-button:hover {
    box-shadow: none !important;
}

.sc-message-list {
    padding: 0 !important;
}

.sc-message-list:nth-child(n-1) {
    padding-bottom: 16px !important;
}

.sc-message {
    width: auto !important;
    padding: 16px 16px 0 16px !important;
    margin: 0 !important;
}

.sc-message--text-content {
    padding-top: 4px;
    padding-bottom: 4px;

    margin: 0;
    font-weight: 500;
}

.sc-message--avatar {
    background-position: bottom !important;
    border-radius: 0 !important;
    align-self: normal !important;
}

th,
td {
    border: 1px solid black;
}
</style>