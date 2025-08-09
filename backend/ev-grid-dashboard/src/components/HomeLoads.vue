<template>
  <div>
    <div class="row total"><span>Total</span><strong>{{ home.total_kw?.toFixed(3) ?? '0.000' }} kW</strong></div>
    <ul class="loads">
      <li v-for="(l, i) in home.loads" :key="i">
        <span class="name">{{ l.name }}</span>
        <span class="meta">{{ l.category }}</span>
        <span :class="['w', l.wasteful ? 'bad' : '']">{{ l.power_w }} W</span>
      </li>
    </ul>
  </div>
</template>
<script>
export default { name: 'HomeLoads', props: { home: { type: Object, default: () => ({ total_kw: 0, loads: [] }) } } }
</script>
<style scoped>
.row.total { display: flex; justify-content: space-between; margin-bottom: 6px; }
.loads { list-style: none; padding: 0; margin: 0; display: grid; gap: 4px; }
.loads li { display: grid; grid-template-columns: 1fr auto auto; gap: 8px; padding: 4px 6px; border: 1px solid #eee; border-radius: 6px; }
.name { font-weight: 600; }
.meta { color: #64748b; font-size: 12px; align-self: center; }
.w { font-variant-numeric: tabular-nums; }
.bad { color: #991b1b; }
</style> 