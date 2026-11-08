import { onMounted, ref } from 'vue'
import { restaurantApi } from '../api/index.js'

export default {
  name: 'PreferencesView',
  setup() {
    const cuisines = ref([])
    const selected = ref([])
    const message = ref('')
    const loading = ref(true)

    onMounted(async () => {
      try {
        const [all, prefs] = await Promise.all([
          restaurantApi.cuisines(),
          restaurantApi.getPreferences(),
        ])
        cuisines.value = all
        selected.value = prefs.map((p) => p.cuisine_id)
      } catch (e) {
        message.value = e.message
      } finally {
        loading.value = false
      }
    })

    const toggle = (id) => {
      if (selected.value.includes(id)) selected.value = selected.value.filter((x) => x !== id)
      else selected.value = [...selected.value, id]
    }

    const save = async () => {
      try {
        await restaurantApi.setPreferences(selected.value)
        message.value = 'Preferences saved. Visit the home page for personalized recommendations.'
      } catch (e) {
        message.value = e.message
      }
    }

    return { cuisines, selected, message, loading, toggle, save }
  },
  template: `
    <div class="container">
      <h1 class="page-title">Cuisine Preferences</h1>
      <p class="muted">Choose your favorite cuisines. Your favorites and reviews help refine future recommendations.</p>
      <p v-if="loading" class="muted">Loading...</p>
      <section v-else class="card panel">
        <div class="chips">
          <button
            v-for="c in cuisines"
            :key="c.cuisine_id"
            type="button"
            class="choice"
            :class="{ on: selected.includes(c.cuisine_id) }"
            @click="toggle(c.cuisine_id)"
          >{{ c.cuisine_name }}</button>
        </div>
        <button class="btn btn-primary" @click="save">Save Preferences</button>
        <p v-if="message" class="tip">{{ message }}</p>
      </section>
    </div>
  `,
}
