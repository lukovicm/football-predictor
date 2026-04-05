<template>
  <v-app :theme="'dark'" style="background:#0A0E1A">
    <!-- Top Navigation -->
    <v-app-bar flat color="surface" border="b">
      <v-app-bar-title>
        <div class="d-flex align-center ga-2">
          <v-icon color="primary" size="28">mdi-soccer</v-icon>
          <span class="text-h6 font-weight-bold text-primary">FootPredict</span>
          <v-chip size="x-small" color="accent" variant="flat" class="ml-1">AI</v-chip>
        </div>
      </v-app-bar-title>
      <template v-slot:append>
        <v-btn icon="mdi-home" to="/" variant="text" />
        <v-chip
          :color="apiHealthy ? 'success' : 'error'"
          size="small"
          variant="tonal"
          class="mr-3"
          :prepend-icon="apiHealthy ? 'mdi-check-circle' : 'mdi-alert-circle'"
        >
          {{ apiHealthy ? 'API OK' : 'Brak klucza API' }}
        </v-chip>
      </template>
    </v-app-bar>

    <v-main style="background:#0A0E1A; min-height:100vh">
      <router-view />
    </v-main>
  </v-app>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const apiHealthy = ref(false)

onMounted(async () => {
  try {
    const { data } = await axios.get('/api/health')
    apiHealthy.value = data.api_key_set
  } catch {
    apiHealthy.value = false
  }
})
</script>
