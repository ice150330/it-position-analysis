import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import { registerEcharts } from './providers/EchartsProvider'
import '../styles/global.scss'
import App from './App.vue'

registerEcharts()

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
