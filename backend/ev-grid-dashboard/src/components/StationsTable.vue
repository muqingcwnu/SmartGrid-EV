<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Station</th>
          <th>Available</th>
          <th>Total</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="s in stations" :key="s.id">
          <td>{{ s.name }}</td>
          <td>{{ s.available_spots }}</td>
          <td>{{ s.total_spots }}</td>
          <td>
            <span :class="['st', s.status === 'Available' ? 'ok' : 'full']">{{ s.status }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
export default {
  name: 'StationsTable',
  props: { stations: { type: Array, default: () => [] } }
}
</script>

<style scoped>
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid #eee; }
th { background: #f9fafb; font-weight: 600; }
.st { padding: 2px 8px; border-radius: 999px; font-size: 12px; border: 1px solid transparent; }
.st.ok { background: #ecfdf5; color: #065f46; border-color: #a7f3d0; }
.st.full { background: #fef2f2; color: #991b1b; border-color: #fecaca; }
</style> 