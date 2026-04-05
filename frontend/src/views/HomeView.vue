<template>
  <v-container fluid class="pa-4 pa-md-6" style="max-width:1400px">

    <!-- Hero Header -->
    <div class="mb-6">
      <h1 class="text-h4 font-weight-bold text-on-background mb-1">
        ⚽ Predykcje Meczów
      </h1>
      <p class="text-body-1 text-medium-emphasis">
        Wybierz zakres dat i ligi — system obliczy prawdopodobieństwa zdarzeń.
      </p>
    </div>

    <!-- Filter Bar -->
    <v-card color="surface" class="mb-5 pa-4" rounded="xl" border>
      <v-row align="center" dense>
        <!-- Date From -->
        <v-col cols="12" sm="3">
          <v-text-field
            v-model="dateFrom"
            label="Data od"
            type="date"
            variant="outlined"
            density="compact"
            color="primary"
            hide-details
            prepend-inner-icon="mdi-calendar"
          />
        </v-col>
        <!-- Date To -->
        <v-col cols="12" sm="3">
          <v-text-field
            v-model="dateTo"
            label="Data do"
            type="date"
            variant="outlined"
            density="compact"
            color="primary"
            hide-details
            prepend-inner-icon="mdi-calendar-end"
          />
        </v-col>
        <!-- Leagues -->
        <v-col cols="12" sm="4">
          <v-select
            v-model="selectedLeagues"
            :items="leagueItems"
            item-title="name"
            item-value="id"
            label="Ligi"
            variant="outlined"
            density="compact"
            color="primary"
            hide-details
            multiple
            chips
            closable-chips
            prepend-inner-icon="mdi-trophy"
          />
        </v-col>
        <!-- Search Button -->
        <v-col cols="12" sm="2">
          <v-btn
            @click="fetchFixtures"
            color="primary"
            block
            :loading="loading"
            size="large"
            rounded="lg"
            prepend-icon="mdi-magnify"
          >
            Szukaj
          </v-btn>
        </v-col>
      </v-row>
    </v-card>

    <!-- Error Alert -->
    <v-alert
      v-if="error"
      type="error"
      variant="tonal"
      class="mb-4"
      rounded="lg"
      closable
      @click:close="error = ''"
    >
      {{ error }}
    </v-alert>

    <!-- No API Key Warning -->
    <v-alert
      v-if="showApiWarning"
      type="warning"
      variant="tonal"
      class="mb-4"
      rounded="lg"
      icon="mdi-key-alert"
    >
      <strong>Brak klucza API!</strong> Zarejestruj się na
      <a href="https://dashboard.api-sports.io" target="_blank" class="text-accent">api-sports.io</a>
      i ustaw zmienną <code>API_FOOTBALL_KEY</code> w pliku <code>.env</code>.
    </v-alert>

    <!-- Stats Bar -->
    <div v-if="fixtures.length" class="d-flex ga-3 mb-4 flex-wrap">
      <v-chip color="primary" variant="tonal" prepend-icon="mdi-soccer">
        {{ fixtures.length }} meczów
      </v-chip>
      <v-chip
        v-for="(count, league) in leagueCounts"
        :key="league"
        color="secondary"
        variant="outlined"
        size="small"
      >
        {{ league }}: {{ count }}
      </v-chip>
    </div>

    <!-- Loading Skeleton -->
    <div v-if="loading">
      <v-skeleton-loader
        v-for="n in 6"
        :key="n"
        type="card"
        class="mb-3"
        color="surface"
      />
    </div>

    <!-- Grouped by Date -->
    <div v-if="!loading && fixtures.length">
      <div v-for="(group, dateKey) in groupedFixtures" :key="dateKey" class="mb-6">
        <!-- Date Header -->
        <div class="d-flex align-center ga-2 mb-3">
          <v-icon color="accent" size="20">mdi-calendar</v-icon>
          <span class="text-subtitle-1 font-weight-bold text-accent">{{ formatDate(dateKey) }}</span>
          <v-chip size="x-small" color="accent" variant="tonal">{{ group.length }}</v-chip>
        </div>

        <!-- Fixture Cards -->
        <v-row dense>
          <v-col
            v-for="fixture in group"
            :key="fixture.fixture.id"
            cols="12" md="6" lg="4"
          >
            <FixtureCard :fixture="fixture" @click="openFixture(fixture.fixture.id)" />
          </v-col>
        </v-row>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="!loading && !fixtures.length && searched" class="text-center py-12">
      <v-icon size="80" color="primary" class="mb-4" style="opacity:.3">mdi-soccer</v-icon>
      <p class="text-h6 text-medium-emphasis">Brak meczów w wybranym zakresie</p>
      <p class="text-body-2 text-disabled">Spróbuj zmienić daty lub wybierz inne ligi</p>
    </div>

    <!-- Initial State -->
    <div v-if="!loading && !searched" class="text-center py-16">
      <div class="mb-6" style="font-size:72px">⚽</div>
      <p class="text-h5 text-medium-emphasis mb-2">Wybierz datę i kliknij Szukaj</p>
      <p class="text-body-2 text-disabled">Domyślnie pokazujemy mecze z następnych 3 dni</p>
    </div>

  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { format, addDays } from 'date-fns'
import { pl } from 'date-fns/locale'
import FixtureCard from '../components/FixtureCard.vue'

const router = useRouter()

const today = new Date()
const dateFrom = ref(format(today, 'yyyy-MM-dd'))
const dateTo = ref(format(addDays(today, 3), 'yyyy-MM-dd'))

const leagueItems = ref([])
const selectedLeagues = ref([39, 140, 78, 106, 2, 61, 135])
const fixtures = ref([])
const loading = ref(false)
const error = ref('')
const searched = ref(false)
const showApiWarning = ref(false)

onMounted(async () => {
  try {
    const { data } = await axios.get('/api/leagues')
    leagueItems.value = data
  } catch {}
  try {
    const { data } = await axios.get('/api/health')
    showApiWarning.value = !data.api_key_set
  } catch {}
  // Auto-search on load
  fetchFixtures()
})

const groupedFixtures = computed(() => {
  const groups = {}
  for (const f of fixtures.value) {
    const d = f.fixture.date.split('T')[0]
    if (!groups[d]) groups[d] = []
    groups[d].push(f)
  }
  return groups
})

const leagueCounts = computed(() => {
  const counts = {}
  for (const f of fixtures.value) {
    const name = f.league.name
    counts[name] = (counts[name] || 0) + 1
  }
  return counts
})

function formatDate(dateStr) {
  try {
    return format(new Date(dateStr), "EEEE, d MMMM yyyy", { locale: pl })
  } catch {
    return dateStr
  }
}

async function fetchFixtures() {
  loading.value = true
  error.value = ''
  searched.value = true
  try {
    const leagueIds = selectedLeagues.value.join(',')
    const { data } = await axios.get('/api/fixtures', {
      params: { date_from: dateFrom.value, date_to: dateTo.value, league_ids: leagueIds }
    })
    fixtures.value = data.fixtures
  } catch (e) {
    error.value = e.response?.data?.detail || 'Błąd połączenia z API'
  } finally {
    loading.value = false
  }
}

function openFixture(id) {
  router.push(`/fixture/${id}`)
}
</script>
