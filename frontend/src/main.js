import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'

import App from './App.vue'
import HomeView from './views/HomeView.vue'
import FixtureView from './views/FixtureView.vue'

const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'dark',
    themes: {
      dark: {
        dark: true,
        colors: {
          primary: '#00E676',
          secondary: '#1DE9B6',
          accent: '#F9A825',
          error: '#FF5252',
          background: '#0A0E1A',
          surface: '#111827',
          'surface-variant': '#1C2333',
          'on-background': '#E8EDF5',
        },
      },
    },
  },
})

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomeView },
    { path: '/fixture/:id', component: FixtureView },
  ],
})

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(vuetify)
app.mount('#app')
