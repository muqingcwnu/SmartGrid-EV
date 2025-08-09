<template>
  <span :class="['badge', normalized]">{{ status }}</span>
</template>

<script>
export default {
  name: 'StatusBadge',
  props: { status: { type: String, default: '' } },
  computed: {
    normalized() {
      const s = (this.status || '').toLowerCase()
      if (s.includes('critical')) return 'critical'
      if (s.includes('high')) return 'warning'
      return 'ok'
    }
  }
}
</script>

<style scoped>
.badge { padding: 2px 8px; border-radius: 999px; font-size: 12px; border: 1px solid transparent; }
.badge.ok { background: #ecfdf5; color: #065f46; border-color: #a7f3d0; }
.badge.warning { background: #fffbeb; color: #92400e; border-color: #fcd34d; }
.badge.critical { background: #fef2f2; color: #991b1b; border-color: #fecaca; }
</style> 