<template>
  <div v-if="alerts && alerts.length" class="alerts">
    <div v-for="(a, i) in alerts" :key="i" :class="['alert', a.level]">
      <strong>{{ a.code }}</strong>: {{ a.message }}
    </div>
  </div>
</template>

<script>
export default {
  name: 'AlertList',
  props: {
    alerts: { type: Array, default: () => [] }
  }
}
</script>

<style scoped>
.alerts { display: grid; gap: 8px; margin: 12px 0; }
.alert { padding: 8px 10px; border-radius: 6px; border: 1px solid #e5e7eb; }
.alert.info { background: #eff6ff; color: #1e3a8a; border-color: #bfdbfe; }
.alert.warning { background: #fffbeb; color: #7c2d12; border-color: #fde68a; }
.alert.critical { background: #fee2e2; color: #7f1d1d; border-color: #fecaca; }
</style> 