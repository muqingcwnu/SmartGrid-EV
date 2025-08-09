<template>
  <div>
    <div class="row"><span>SOC:</span><strong>{{ car.soc_pct ?? '-' }}%</strong></div>
    <div class="row"><span>Charging:</span><strong>{{ car.charging_kw ?? 0 }} kW</strong></div>
    <div class="row"><span>Est. Range:</span><strong>{{ car.est_range_miles ?? '-' }} miles</strong></div>
  </div>
</template>
<script>
export default { name: 'CarCard', props: { car: { type: Object, default: () => ({}) } } }
</script>
<style scoped>
.row { display: flex; justify-content: space-between; padding: 2px 0; }
</style> 