<template>
  <div class="chart-wrap">
    <canvas ref="canvas" height="140"></canvas>
  </div>
</template>

<script>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { Chart, LineController, LineElement, PointElement, LinearScale, TimeScale, Filler, Decimation, Title, Tooltip, Legend } from 'chart.js'
import 'chartjs-adapter-date-fns'

Chart.register(LineController, LineElement, PointElement, LinearScale, TimeScale, Filler, Decimation, Title, Tooltip, Legend)

export default {
  name: 'ConsumptionChart',
  props: {
    points: { type: Array, default: () => [] }
  },
  setup(props) {
    const canvas = ref(null)
    let chart

    function buildGradient(ctx) {
      const gradient = ctx.createLinearGradient(0, 0, 0, 140)
      gradient.addColorStop(0, 'rgba(66, 185, 131, 0.35)')
      gradient.addColorStop(1, 'rgba(66, 185, 131, 0.02)')
      return gradient
    }

    function upsertChart() {
      if (!canvas.value) return
      const ctx = canvas.value.getContext('2d')
      const data = props.points || []
      const labels = data.map(p => new Date(p.t))

      const ds = {
        label: 'Consumption (kW)',
        data: data.map(p => ({ x: new Date(p.t), y: p.v })),
        borderColor: '#42b983',
        backgroundColor: buildGradient(ctx),
        fill: 'start',
        borderWidth: 2,
        pointRadius: 0,
        tension: 0.25,
      }

      if (!chart) {
        chart = new Chart(ctx, {
          type: 'line',
          data: { labels, datasets: [ds] },
          options: {
            parsing: false,
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
              legend: { display: false },
              title: { display: false },
              decimation: { enabled: true, algorithm: 'lttb' },
              tooltip: { callbacks: { label: (ctx) => `${ctx.parsed.y} kW` } }
            },
            scales: {
              x: {
                type: 'time',
                time: { unit: 'second', tooltipFormat: 'HH:mm:ss' },
                grid: { display: false },
                ticks: { autoSkip: true, maxRotation: 0 }
              },
              y: {
                title: { display: true, text: 'kW' },
                grid: { color: 'rgba(0,0,0,0.06)' },
                ticks: { precision: 1 }
              }
            }
          }
        })
      } else {
        chart.data.datasets[0].data = ds.data
        chart.update('none')
      }
    }

    watch(() => props.points, upsertChart, { deep: true })

    onMounted(() => upsertChart())
    onUnmounted(() => chart && chart.destroy())

    return { canvas }
  }
}
</script>

<style scoped>
.chart-wrap { position: relative; width: 100%; height: 280px; }
</style> 