<!-- Markiert OpenShift-spezifische Inhalte: <Ocp /> oder <Ocp label="ODF" /> -->
<script setup lang="ts">
defineProps<{ label?: string }>()
</script>

<template>
  <span class="ocp-badge">{{ label ?? 'OpenShift' }}</span>
</template>
