<template>
  <v-card
    color="surface-variant"
    rounded="xl"
    border
    class="fixture-card cursor-pointer"
    hover
    @click="$emit('click')"
  >
    <!-- League Header -->
    <div class="d-flex align-center ga-2 px-4 pt-3 pb-1">
      <v-avatar size="20">
        <v-img :src="fixture.league.logo" />
      </v-avatar>
      <span class="text-caption text-medium-emphasis">{{ fixture.league.name }} · {{ fixture.league.country }}</span>
      <v-spacer />
      <v-chip size="x-small" :color="statusColor" variant="flat">{{ statusLabel }}</v-chip>
    </div>

    <v-card-text class="pa-4">
      <!-- Teams Row -->
      <div class="d-flex align-center justify-space-between mb-3">
        <!-- Home Team -->
        <div class="d-flex align-center ga-2 flex-1">
          <v-avatar size="36" rounded="0">
            <v-img :src="fixture.teams.home.logo" />
          </v-avatar>
          <span class="text-body-2 font-weight-semibold text-truncate" style="max-width:100px">
            {{ fixture.teams.home.name }}
          </span>
        </div>

        <!-- Score / Time -->
        <div class="text-center px-2">
          <div v-if="isFinished || isLive" class="text-h6 font-weight-bold">
            <span :class="{ 'text-primary': homeWin }">{{ fixture.goals.home ?? 0 }}</span>
            <span class="text-disabled mx-1">:</span>
            <span :class="{ 'text-primary': awayWin }">{{ fixture.goals.away ?? 0 }}</span>
          </div>
          <div v-else class="text-body-1 font-weight-bold text-accent">
            {{ kickoffTime }}
          </div>
          <div class="text-caption text-disabled">{{ fixture.fixture.venue?.name || 'TBD' }}</div>
        </div>

        <!-- Away Team -->
        <div class="d-flex align-center ga-2 flex-1 justify-end">
          <span class="text-body-2 font-weight-semibold text-truncate text-right" style="max-width:100px">
            {{ fixture.teams.away.name }}
          </span>
          <v-avatar size="36" rounded="0">
            <v-img :src="fixture.teams.away.logo" />
          </v-avatar>
        </div>
      </div>

      <!-- Quick Prediction Bar -->
      <div class="prediction-bar rounded-lg overflow-hidden d-flex" style="height:6px">
        <div
          class="bg-primary"
          :style="{ width: homeProb + '%' }"
          :title="fixture.teams.home.name + ': ' + homeProb + '%'"
        />
        <div
          class="bg-warning"
          :style="{ width: drawProb + '%' }"
          title="Remis"
        />
        <div
          class="bg-error"
          :style="{ width: awayProb + '%' }"
          :title="fixture.teams.away.name + ': ' + awayProb + '%'"
        />
      </div>
      <div class="d-flex justify-space-between text-caption text-disabled mt-1">
        <span>{{ homeProb }}%</span>
        <span>X {{ drawProb }}%</span>
        <span>{{ awayProb }}%</span>
      </div>
    </v-card-text>

    <v-divider />
    <div class="px-4 py-2 d-flex align-center">
      <v-icon size="14" color="primary" class="mr-1">mdi-chart-line</v-icon>
      <span class="text-caption text-primary">Kliknij aby zobaczyć analizę</span>
      <v-spacer />
      <v-icon size="16" color="primary">mdi-chevron-right</v-icon>
    </div>
  </v-card>
</template>

<script setup>
import { computed } from 'vue'
import { format } from 'date-fns'

const props = defineProps({
  fixture: { type: Object, required: true }
})
defineEmits(['click'])

const status = computed(() => props.fixture.fixture.status.short)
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
  try {
    return format(new Date(props.fixture.fixture.date), 'HH:mm')
  } catch { return '--:--' }
})

const homeWin = computed(() =>
  (props.fixture.goals.home ?? 0) > (props.fixture.goals.away ?? 0)
)
const awayWin = computed(() =>
  (props.fixture.goals.away ?? 0) > (props.fixture.goals.home ?? 0)
)

// Simple probability based on fixture data or defaults
const homeProb = computed(() => props.fixture._homeProb ?? 45)
const drawProb = computed(() => props.fixture._drawProb ?? 25)
const awayProb = computed(() => props.fixture._awayProb ?? 30)
</script>

<style scoped>
.fixture-card {
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.fixture-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 32px rgba(0, 230, 118, 0.12) !important;
}
.cursor-pointer { cursor: pointer; }
.bg-warning { background: #F9A825; }
</style>
