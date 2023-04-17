<script setup>
import { ref } from 'vue';
import { marked } from 'marked';

const chatBotLogo = 'https://cdn-icons-png.flaticon.com/512/2040/2040946.png';

// List of participants in the Chat
const participants = ref([
    {
        id: 'SYSTEM',
        name: 'ChatNext Bot',
        imageUrl: chatBotLogo
    }
]);

const titleImageUrl = ref(chatBotLogo);

const messageList = ref([{
    id: 'default', type: 'text', author: `SYSTEM`, data: { text: `Hi, how can I help you today?`, time: new Date().toISOString() }
}]);

const isChatOpen = ref(false);
const showTypingIndicator = ref('');

const colors = ref({
    header: {
        bg: 'var(--primary)',
        text: '#ffffff'
    },
    launcher: {
        bg: 'var(--primary)',
    },
    messageList: {
        bg: '#ffffff'
    },
    sentMessage: {
        bg: 'var(--primary)',
        text: '#ffffff'
    },
    receivedMessage: {
        bg: '#f4f7f9',
        text: '#565867',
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
    if (message.text === '') return;
    messageObject.value = message;
    messageList.value = [...messageList.value, message]

    setTimeout(() => {
        showTypingIndicator.value = 'true';
    }, 500);
};

const openChat = () => {
    isChatOpen.value = true;
    initTime.value = new Date().getTime();
};

const closeChat = () => {
    isChatOpen.value = false;

    showTypingIndicator.value = '';
};

let voteObject = ref({});
const vote = (vote, id) => {
    if (!id) return;
    const message = messageList.value.find((message) => message.id === id);
    if (!message) return;

    message.liked = vote === 1;
    message.disliked = vote === -1;

    messageList.value = [...messageList.value];

    voteObject.value = { vote, id };
};

// Takes out the time from given date
const initTime = ref('');
const extractTimeFromDate = (dateString) => {
    const secondsPast = (initTime.value - new Date(dateString).getTime()) / 1000;
    if (secondsPast < 60) {
        return `a few seconds ago`;
    }
    if (secondsPast < 3600) {
        return `${parseInt(secondsPast / 60)} minutes ago`;
    }
    if (secondsPast <= 86400) {
        return `${parseInt(secondsPast / 3600)} hours ago`;
    }
};

const markdownToHtml = (html) => {
    return marked(html);
};

// These are exposed method, being used by controller
const setDisableTypingIndicator = () => {
    showTypingIndicator.value = '';
};

const addMessageToList = (message) => {
    messageList.value = [...messageList.value,
    {
        type: 'text', id: message.id, author: message.author, data: { text: message.message, time: message.time }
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
        :messageList="messageList" :isOpen="isChatOpen" :close="closeChat" :open="openChat" :showFile="false"
        :showTypingIndicator="showTypingIndicator" :showLauncher="true" :showCloseButton="true" :colors="colors"
        :alwaysScrollToBottom="alwaysScrollToBottom" :disableUserListToggle="true" :messageStyling="messageStyling">

        <!-- Text that appears on the Chat Header -->
        <template v-slot:header>
            ChatNext
        </template>

        <!-- Allows us to use the Toolbox panel, i.e Emojis -->
        <template v-slot:text-message-toolbox="message">
            <button v-if="!message.me && message.message.id !== 'default' && message.message.type === 'text'"
                @click="vote(1, message.message.id)">
                👍
            </button>
            <button v-if="!message.me && message.message.id !== 'default' && message.message.type === 'text'"
                @click="vote(-1, message.message.id)">
                👎
            </button>
        </template>

        <!-- Main Message body, more Customization will be done -->
        <template v-slot:text-message-body="message">
            <div v-if="message.message.sub !== 'text'" class="sc-message--text-content"
                v-html="markdownToHtml(message.message.data.text)">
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
            <span class="icon-vote" v-if="message.message.liked">👍</span>
            <span class="icon-vote" v-if="message.message.disliked">👎</span>
            <span class="time-ago" v-if="message.message.data.time">{{ extractTimeFromDate(message.message.data.time)
            }}</span>
        </template>

        <!-- Support/System messages -->
        <template v-slot:system-message-body="{ message }">{{ message.text }} </template>
    </beautiful-chat>
</template>

<style>
/* Custom Style */
.sc-launcher {
    font-family: inherit !important;
}

.sc-header--img {
    height: 50px !important;
    border-radius: 0 !important;
    padding: 0 !important;
}

.sc-header--title {
    padding: 10px 16px !important;
    font-weight: 500 !important;
}

.sc-header--title.enabled:hover {
    box-shadow: none !important;
}

.sc-header--close-button {
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    margin-right: 0 !important;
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
    font-weight: 400;
}

.sc-message--text-content p {
    margin-bottom: 0;
}

.time-ago {
    font-size: 12px;
}

.sc-message--avatar {
    background-position: bottom !important;
    border-radius: 0 !important;
    align-self: normal !important;
}

.sc-typing-indicator {
    padding: 6px 10px !important;
}

.sc-typing-indicator span {
    height: 6px !important;
    width: 6px !important;
}

.sc-user-input.active {
    box-shadow: none !important;
}

.icon-vote {
    position: absolute;
    top: 0;
    right: 0;
    margin: 8px;
}

th,
td {
    border: 1px solid black;
}
</style>