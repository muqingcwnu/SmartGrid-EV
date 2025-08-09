<template>
  <div class="container" :class="{ dark: prefs.dark }">
    <header class="header">
      <h1>EV Grid Dashboard</h1>
      <div class="actions">
        <a class="btn" :href="exportUrl" download>Download CSV</a>
      </div>
      <div class="prefs">
        <label>
          Refresh (s):
          <input type="number" min="1" v-model.number="prefs.refreshSec" @change="applyPrefs" />
        </label>
        <label>
          Min alert level:
          <select v-model="prefs.minLevel" @change="applyPrefs">
            <option value="info">info</option>
            <option value="warning">warning</option>
            <option value="critical">critical</option>
          </select>
        </label>
        <label class="toggle">
          <input type="checkbox" v-model="prefs.dark" @change="applyPrefs" />
          <span>Dark</span>
        </label>
      </div>
    </header>

    <section>
      <AlertList :alerts="filteredAlerts" />
      <div v-if="errorMsg" class="error">{{ errorMsg }}</div>
    </section>

    <section class="grid">
      <div class="card">
        <h3>Grid</h3>
        <p>Status: <StatusBadge :status="data.grid.status" /></p>
        <p>Load: <strong>{{ data.grid.load_mw }}</strong> MW</p>
        <p>Renewables: <strong>{{ data.grid.renewable_pct }}</strong>%</p>
      </div>
      <div class="card">
        <h3>User</h3>
        <p>Now: <strong>{{ data.user.current_consumption_kw }}</strong> kW</p>
        <p>Active: <strong>{{ data.user.session_active ? 'Yes' : 'No' }}</strong></p>
      </div>
      <div class="card">
        <h3>EV</h3>
        <CarCard :car="data.car || {}" />
      </div>
      <div class="card">
        <h3>Home Loads</h3>
        <HomeLoads :home="data.home || { total_kw: 0, loads: [] }" />
      </div>
      <div class="card wide">
        <h3>Consumption</h3>
        <ConsumptionChart :points="data.history.consumption_kw" />
      </div>
      <div class="card wide">
        <h3>Stations</h3>
        <StationsTable :stations="data.stations" />
      </div>
    </section>
  </div>
</template>

<script>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import AlertList from './components/AlertList.vue'
import StatusBadge from './components/StatusBadge.vue'
import StationsTable from './components/StationsTable.vue'
import ConsumptionChart from './components/ConsumptionChart.vue'
import CarCard from './components/CarCard.vue'
import HomeLoads from './components/HomeLoads.vue'

const LEVEL_ORDER = { info: 0, warning: 1, critical: 2 }

export default {
  components: { AlertList, StatusBadge, StationsTable, ConsumptionChart, CarCard, HomeLoads },
  setup() {
    const data = reactive({ grid: {}, stations: [], user: {}, history: { consumption_kw: [] }, alerts: [] })
    const errorMsg = ref('')
    let timer

    const saved = JSON.parse(localStorage.getItem('prefs') || '{}')
    const prefs = reactive({ refreshSec: saved.refreshSec || 3, minLevel: saved.minLevel || 'info', dark: !!saved.dark })

    const filteredAlerts = computed(() => {
      const minOrd = LEVEL_ORDER[prefs.minLevel] || 0
      return (data.alerts || []).filter(a => (LEVEL_ORDER[a.level] || 0) >= minOrd)
    })

    const base = process.env.VUE_APP_API_BASE || 'http://localhost:5000'
    const token = process.env.VUE_APP_API_TOKEN
    const exportUrl = computed(() => `${base}/export`)

    async function fetchStatus() {
      try {
        const res = await fetch(`${base}/status`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!res.ok) {
          errorMsg.value = `Backend error ${res.status}`
          return
        }
        const json = await res.json()
        Object.assign(data, json)
        errorMsg.value = ''
      } catch (e) {
        console.error('Failed to fetch status', e)
        errorMsg.value = 'Failed to reach backend API.'
      }
    }

    function applyPrefs() {
      localStorage.setItem('prefs', JSON.stringify({ refreshSec: prefs.refreshSec, minLevel: prefs.minLevel, dark: prefs.dark }))
      if (timer) clearInterval(timer)
      timer = setInterval(fetchStatus, Math.max(1, prefs.refreshSec) * 1000)
    }

    onMounted(() => {
      fetchStatus()
      applyPrefs()
    })
    onUnmounted(() => clearInterval(timer))

    return { data, errorMsg, prefs, filteredAlerts, applyPrefs, exportUrl }
  }
}
</script>

<style>
:root { color-scheme: light; }
.container { max-width: 1100px; margin: 20px auto; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; padding: 0 16px; background: #f8fafc; color: #0f172a; }
.container.dark { background: #0b1220; color: #e5e7eb; }
.header { display: grid; grid-template-columns: auto auto 1fr; align-items: center; gap: 16px; margin-bottom: 12px; }
.actions { display: flex; gap: 8px; }
.btn { display: inline-block; padding: 6px 10px; border: 1px solid #cbd5e1; background: #fff; color: #0f172a; border-radius: 8px; text-decoration: none; }
.container.dark .btn { background: #0f172a; color: #e5e7eb; border-color: #334155; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 900px) { .grid { grid-template-columns: 1fr; } .header { grid-template-columns: 1fr; gap: 8px; } }
.card { border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px; background: #fff; }
.container.dark .card { background: #111827; border-color: #374151; }
.card.wide { grid-column: 1 / -1; }
.error { margin: 10px 0; color: #7f1d1d; background: #fee2e2; border: 1px solid #fecaca; padding: 8px 10px; border-radius: 6px; }
.prefs { display: flex; gap: 12px; align-items: center; justify-self: end; }
.prefs label { display: flex; gap: 6px; align-items: center; }
.toggle { user-select: none; }
</style>
