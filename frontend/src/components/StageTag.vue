<template>
  <span class="inline-block text-xs font-medium px-2 py-0.5 rounded-full" :class="colors[props.stage] || 'bg-gray-100 text-gray-600'">
    {{ props.stage }}
  </span>
</template>

<script setup>
const props = defineProps({ stage: String })

const colors = {
  Applied:      'bg-blue-100 text-blue-700',
  Responded:    'bg-yellow-100 text-yellow-700',
  'Interview 1': 'bg-purple-100 text-purple-700',
  'Interview 2': 'bg-purple-200 text-purple-800',
  Offer:        'bg-green-100 text-green-700',
  Rejected:     'bg-red-100 text-red-700',
  Ghosted:      'bg-gray-100 text-gray-500',
}
</script>
