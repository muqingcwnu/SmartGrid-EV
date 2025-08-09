# EV Grid Dashboard (Simulated)

This project provides a simulated Flask backend API and a Vue.js frontend dashboard to visualize grid status, charging station availability, and user consumption with a simple chart.

## Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Vue CLI (`@vue/cli`)

## Backend (Flask)

1. Create and activate a virtual environment (PowerShell):
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run the API:
   ```powershell
   python app.py
   ```
4. Test endpoints:
   - Health: `http://localhost:5000/health`
   - Status: `http://localhost:5000/status`

## Frontend (Vue.js)

1. Install Vue CLI globally (if not installed):
   ```powershell
   npm install -g @vue/cli
   ```
2. Create the project:
   ```powershell
   cd ..
   vue create ev-grid-dashboard
   # Choose Vue 3 defaults
   ```
3. Change into project directory and install Chart.js:
   ```powershell
   cd ev-grid-dashboard
   npm install chart.js
   ```
4. Add an API base URL environment file `/.env.development`:
   ```
   VUE_APP_API_BASE=http://localhost:5000
   ```
5. Replace `src/App.vue` and add a simple chart component (see below). Start the dev server:
   ```powershell
   npm run serve
   ```

## Example Frontend Integration Snippet

Use the following minimal example to fetch backend data and render a simple consumption chart with Chart.js.

`src/App.vue`:
```vue
<template>
  <div class="container">
    <h1>EV Grid Dashboard</h1>
    <div class="cards">
      <div class="card">
        <h3>Grid</h3>
        <p>Status: {{ data.grid.status }}</p>
        <p>Load: {{ data.grid.load_mw }} MW</p>
        <p>Renewables: {{ data.grid.renewable_pct }}%</p>
      </div>
      <div class="card">
        <h3>User</h3>
        <p>Now: {{ data.user.current_consumption_kw }} kW</p>
        <p>Active: {{ data.user.session_active ? 'Yes' : 'No' }}</p>
      </div>
    </div>

    <h3>Consumption History</h3>
    <canvas ref="chartEl" height="120"></canvas>

    <h3>Stations</h3>
    <ul>
      <li v-for="s in data.stations" :key="s.id">
        {{ s.name }} - {{ s.available_spots }}/{{ s.total_spots }} ({{ s.status }})
      </li>
    </ul>
  </div>
</template>

<script>
import { onMounted, onUnmounted, reactive, ref } from 'vue'
import { Chart, LineController, LineElement, PointElement, LinearScale, TimeSeriesScale, Title, Tooltip, Legend } from 'chart.js'

Chart.register(LineController, LineElement, PointElement, LinearScale, TimeSeriesScale, Title, Tooltip, Legend)

export default {
  setup() {
    const data = reactive({ grid: {}, stations: [], user: {}, history: { consumption_kw: [] } })
    const chartEl = ref(null)
    let chart
    let timer

    const base = process.env.VUE_APP_API_BASE || 'http://localhost:5000'

    async function fetchStatus() {
      const res = await fetch(`${base}/status`)
      const json = await res.json()
      Object.assign(data, json)
      updateChart()
    }

    function updateChart() {
      const labels = data.history.consumption_kw.map(p => new Date(p.t))
      const values = data.history.consumption_kw.map(p => p.v)
      if (!chart) {
        chart = new Chart(chartEl.value.getContext('2d'), {
          type: 'line',
          data: {
            labels,
            datasets: [{ label: 'kW', data: values, borderColor: '#42b983', fill: false, tension: 0.2 }]
          },
          options: { responsive: true, animation: false }
        })
      } else {
        chart.data.labels = labels
        chart.data.datasets[0].data = values
        chart.update('none')
      }
    }

    onMounted(() => {
      fetchStatus()
      timer = setInterval(fetchStatus, 3000)
    })
    onUnmounted(() => clearInterval(timer))

    return { data, chartEl }
  }
}
</script>

<style>
.container { max-width: 960px; margin: 20px auto; font-family: system-ui, sans-serif; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.card { border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px; }
</style>
```

## Tips
- Keep backend and frontend running simultaneously during development.
- Use Postman or `Invoke-WebRequest` in PowerShell to test endpoints.
- Commit frequently and document progress. 