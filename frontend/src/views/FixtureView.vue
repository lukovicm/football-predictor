<template>
  <v-container fluid class="pa-4 pa-md-6" style="max-width:1200px">

    <!-- Back Button -->
    <v-btn
      to="/"
      variant="text"
      prepend-icon="mdi-arrow-left"
      class="mb-4"
      color="primary"
    >Wróć do listy</v-btn>

    <!-- Loading -->
    <div v-if="loading">
      <v-skeleton-loader type="article" color="surface" />
    </div>

    <!-- Error -->
    <v-alert v-if="error" type="error" class="mb-4" rounded="lg">{{ error }}</v-alert>

    <!-- Content -->
    <div v-if="data && !loading">

      <!-- Match Header Card -->
      <v-card color="surface" rounded="xl" class="mb-4 overflow-hidden" border>
        <div class="match-bg pa-6">
          <div class="d-flex align-center ga-2 mb-4">
            <v-avatar size="24">
              <v-img :src="data.fixture.league.logo" />
            </v-avatar>
            <span class="text-subtitle-2 text-medium-emphasis">
              {{ data.fixture.league.name }} · {{ data.fixture.league.season }}
            </span>
            <v-spacer />
            <v-chip size="small" :color="statusColor" variant="flat">{{ statusLabel }}</v-chip>
          </div>

          <div class="d-flex align-center justify-space-between">
            <!-- Home -->
            <div class="text-center flex-1">
              <v-avatar size="72" rounded="0" class="mb-2">
                <v-img :src="data.fixture.teams.home.logo" />
              </v-avatar>
              <div class="text-h6 font-weight-bold">{{ data.fixture.teams.home.name }}</div>
              <v-chip size="x-small" color="primary" variant="tonal" class="mt-1">Gospodarze</v-chip>
            </div>

            <!-- Score -->
            <div class="text-center px-4">
              <div class="text-h3 font-weight-black" v-if="isFinished || isLive">
                {{ data.fixture.goals.home ?? 0 }} – {{ data.fixture.goals.away ?? 0 }}
              </div>
              <div class="text-h4 font-weight-black text-accent" v-else>
                {{ kickoffTime }}
              </div>
              <div class="text-caption text-disabled">
                {{ formatDate(data.fixture.fixture.date) }}
              </div>
              <div class="text-caption text-disabled mt-1">
                <v-icon size="12">mdi-map-marker</v-icon>
                {{ data.fixture.fixture.venue?.name || 'Brak info' }}
              </div>
            </div>

            <!-- Away -->
            <div class="text-center flex-1">
              <v-avatar size="72" rounded="0" class="mb-2">
                <v-img :src="data.fixture.teams.away.logo" />
              </v-avatar>
              <div class="text-h6 font-weight-bold">{{ data.fixture.teams.away.name }}</div>
              <v-chip size="x-small" color="error" variant="tonal" class="mt-1">Goście</v-chip>
            </div>
          </div>
        </div>
      </v-card>

      <!-- TOP PREDICTION -->
      <v-card color="primary" rounded="xl" class="mb-4 pa-4" variant="tonal">
        <div class="d-flex align-center ga-3">
          <v-icon size="36" color="primary">mdi-star-circle</v-icon>
          <div>
            <div class="text-caption text-medium-emphasis">Najbardziej prawdopodobne zdarzenie</div>
            <div class="text-h6 font-weight-bold text-primary">
              {{ preds.top_prediction.label }}
            </div>
          </div>
          <v-spacer />
          <div class="text-h4 font-weight-black text-primary">
            {{ preds.top_prediction.probability }}%
          </div>
        </div>
        <v-progress-linear
          :model-value="preds.top_prediction.probability"
          color="primary"
          height="6"
          rounded
          class="mt-3"
        />
      </v-card>

      <v-row>
        <!-- Win/Draw/Loss -->
        <v-col cols="12" md="6">
          <v-card color="surface" rounded="xl" border class="pa-4 h-100">
            <div class="d-flex align-center ga-2 mb-4">
              <v-icon color="primary">mdi-trophy</v-icon>
              <span class="text-subtitle-1 font-weight-bold">Wynik meczu</span>
            </div>

            <div class="mb-3">
              <div class="d-flex justify-space-between text-body-2 mb-1">
                <span>{{ preds.win_probabilities.home_team }}</span>
                <span class="font-weight-bold text-primary">{{ preds.win_probabilities.home }}%</span>
              </div>
              <v-progress-linear
                :model-value="preds.win_probabilities.home"
                color="primary"
                height="10"
                rounded
              />
            </div>
            <div class="mb-3">
              <div class="d-flex justify-space-between text-body-2 mb-1">
                <span>Remis</span>
                <span class="font-weight-bold text-warning">{{ preds.win_probabilities.draw }}%</span>
              </div>
              <v-progress-linear
                :model-value="preds.win_probabilities.draw"
                color="warning"
                height="10"
                rounded
              />
            </div>
            <div>
              <div class="d-flex justify-space-between text-body-2 mb-1">
                <span>{{ preds.win_probabilities.away_team }}</span>
                <span class="font-weight-bold text-error">{{ preds.win_probabilities.away }}%</span>
              </div>
              <v-progress-linear
                :model-value="preds.win_probabilities.away"
                color="error"
                height="10"
                rounded
              />
            </div>
          </v-card>
        </v-col>

        <!-- Goals -->
        <v-col cols="12" md="6">
          <v-card color="surface" rounded="xl" border class="pa-4 h-100">
            <div class="d-flex align-center ga-2 mb-4">
              <v-icon color="accent">mdi-soccer</v-icon>
              <span class="text-subtitle-1 font-weight-bold">Bramki</span>
              <v-chip size="x-small" color="accent" variant="tonal">
                Oczek.: {{ preds.goals.avg_expected }}
              </v-chip>
            </div>

            <v-row dense>
              <v-col cols="6" v-for="item in goalItems" :key="item.label">
                <v-card color="surface-variant" rounded="lg" class="pa-3 text-center">
                  <div class="text-h6 font-weight-black" :class="probColor(item.value)">
                    {{ item.value }}%
                  </div>
                  <div class="text-caption text-medium-emphasis">{{ item.label }}</div>
                </v-card>
              </v-col>
            </v-row>
          </v-card>
        </v-col>

        <!-- Corners -->
        <v-col cols="12" md="6">
          <v-card color="surface" rounded="xl" border class="pa-4 h-100">
            <div class="d-flex align-center ga-2 mb-4">
              <v-icon color="secondary">mdi-flag-triangle</v-icon>
              <span class="text-subtitle-1 font-weight-bold">Rzuty rożne</span>
              <v-chip size="x-small" color="secondary" variant="tonal">
                Oczek.: {{ preds.corners.avg_expected }}
              </v-chip>
            </div>

            <v-row dense>
              <v-col cols="4" v-for="item in cornerItems" :key="item.label">
                <v-card color="surface-variant" rounded="lg" class="pa-3 text-center">
                  <div class="text-h6 font-weight-black" :class="probColor(item.value)">
                    {{ item.value }}%
                  </div>
                  <div class="text-caption text-medium-emphasis">{{ item.label }}</div>
                </v-card>
              </v-col>
            </v-row>
          </v-card>
        </v-col>

        <!-- Cards -->
        <v-col cols="12" md="6">
          <v-card color="surface" rounded="xl" border class="pa-4 h-100">
            <div class="d-flex align-center ga-2 mb-4">
              <v-icon color="warning">mdi-cards</v-icon>
              <span class="text-subtitle-1 font-weight-bold">Kartki żółte</span>
              <v-chip size="x-small" color="warning" variant="tonal">
                Oczek.: {{ preds.cards.avg_yellow_expected }}
              </v-chip>
            </div>

            <v-row dense>
              <v-col cols="4" v-for="item in cardItems" :key="item.label">
                <v-card color="surface-variant" rounded="lg" class="pa-3 text-center">
                  <div class="text-h6 font-weight-black" :class="probColor(item.value)">
                    {{ item.value }}%
                  </div>
                  <div class="text-caption text-medium-emphasis">{{ item.label }}</div>
                </v-card>
              </v-col>
            </v-row>
          </v-card>
        </v-col>

        <!-- Shots -->
        <v-col cols="12">
          <v-card color="surface" rounded="xl" border class="pa-4">
            <div class="d-flex align-center ga-2 mb-4">
              <v-icon color="error">mdi-soccer-field</v-icon>
              <span class="text-subtitle-1 font-weight-bold">Strzały na bramkę (średnia)</span>
            </div>
            <v-row>
              <v-col cols="12" sm="4" class="text-center">
                <div class="text-h4 font-weight-black text-primary">{{ preds.shots.home_avg }}</div>
                <div class="text-caption text-disabled">{{ data.fixture.teams.home.name }}</div>
              </v-col>
              <v-col cols="12" sm="4" class="text-center">
                <div class="text-h4 font-weight-black text-secondary">{{ preds.shots.total_avg }}</div>
                <div class="text-caption text-disabled">Łącznie</div>
              </v-col>
              <v-col cols="12" sm="4" class="text-center">
                <div class="text-h4 font-weight-black text-error">{{ preds.shots.away_avg }}</div>
                <div class="text-caption text-disabled">{{ data.fixture.teams.away.name }}</div>
              </v-col>
            </v-row>
            <!-- Visual bar comparison -->
            <div class="mt-3">
              <div class="d-flex rounded-xl overflow-hidden" style="height:12px">
                <div
                  class="bg-primary"
                  :style="{ width: shotHomeWidth + '%' }"
                />
                <div
                  class="bg-error"
                  :style="{ width: 100 - shotHomeWidth + '%' }"
                />
              </div>
              <div class="d-flex justify-space-between text-caption text-disabled mt-1">
                <span>Gospodarze {{ shotHomeWidth }}%</span>
                <span>Goście {{ 100 - shotHomeWidth }}%</span>
              </div>
            </div>
          </v-card>
        </v-col>
      </v-row>

      <!-- H2H info -->
      <v-alert
        type="info"
        variant="tonal"
        class="mt-4"
        icon="mdi-information"
        rounded="lg"
      >
        Predykcje bazują na ostatnich <strong>{{ data.h2h_count }}</strong> bezpośrednich starciach oraz
        statystykach sezonowych obu drużyn. Im więcej danych H2H, tym dokładniejsze wyniki.
      </v-alert>
    </div>

  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import { format } from 'date-fns'
import { pl } from 'date-fns/locale'

const route = useRoute()
const data = ref(null)
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const { data: d } = await axios.get(`/api/predictions/${route.params.id}`)
    data.value = d
  } catch (e) {
    error.value = e.response?.data?.detail || 'Nie udało się załadować danych'
  } finally {
    loading.value = false
  }
})

const preds = computed(() => data.value?.predictions)
const status = computed(() => data.value?.fixture.fixture.status.short)
const isFinished = computed(() => ['FT', 'AET', 'PEN'].includes(status.value))
const isLive = computed(() => ['1H', 'HT', '2H', 'ET', 'BT', 'P'].includes(status.value))

const statusColor = computed(() => {
  if (isLive.value) return 'error'
  if (isFinished.value) return 'success'
  return 'secondary'
})

const statusLabel = computed(() => {
  if (isLive.value) return '🔴 LIVE'
  if (isFinished.value) return 'Zakończony'
  return 'Zaplanowany'
})

const kickoffTime = computed(() => {
  try { return format(new Date(data.value.fixture.fixture.date), 'HH:mm') }
  catch { return '--:--' }
})

function formatDate(d) {
  try { return format(new Date(d), "EEEE, d MMMM yyyy · HH:mm", { locale: pl }) }
  catch { return d }
}

const goalItems = computed(() => preds.value ? [
  { label: 'Over 1.5', value: preds.value.goals.over_1_5 },
  { label: 'Over 2.5', value: preds.value.goals.over_2_5 },
  { label: 'Over 3.5', value: preds.value.goals.over_3_5 },
  { label: 'Under 2.5', value: preds.value.goals.under_2_5 },
  { label: 'BTTS Tak', value: preds.value.goals.btts_yes },
  { label: 'BTTS Nie', value: preds.value.goals.btts_no },
] : [])

const cornerItems = computed(() => preds.value ? [
  { label: 'Over 8.5', value: preds.value.corners.over_8_5 },
  { label: 'Over 10.5', value: preds.value.corners.over_10_5 },
  { label: 'Over 12.5', value: preds.value.corners.over_12_5 },
] : [])

const cardItems = computed(() => preds.value ? [
  { label: 'Over 2.5', value: preds.value.cards.over_2_5 },
  { label: 'Over 3.5', value: preds.value.cards.over_3_5 },
  { label: 'Over 4.5', value: preds.value.cards.over_4_5 },
] : [])

const shotHomeWidth = computed(() => {
  if (!preds.value) return 50
  const h = preds.value.shots.home_avg
  const a = preds.value.shots.away_avg
  const total = h + a || 1
  return Math.round(h / total * 100)
})

function probColor(val) {
  if (val >= 70) return 'text-success'
  if (val >= 50) return 'text-primary'
  if (val >= 35) return 'text-warning'
  return 'text-error'
}
</script>

<style scoped>
.match-bg {
  background: linear-gradient(135deg, rgba(0,230,118,0.05) 0%, rgba(29,233,182,0.05) 100%);
}
</style>
