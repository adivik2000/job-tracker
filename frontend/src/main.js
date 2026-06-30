import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

// Create the Vue app and install the shared plugins once at startup.
const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
