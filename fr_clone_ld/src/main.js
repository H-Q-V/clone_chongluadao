import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import router from './helper/router'
import { usePrimeVue } from './helper/primevue'
const app = createApp(App)
usePrimeVue(app)
app.use(router)
app.mount('#app')
