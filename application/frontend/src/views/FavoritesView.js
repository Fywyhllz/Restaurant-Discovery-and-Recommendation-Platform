import { onMounted, ref } from 'vue'
import { restaurantApi } from '../api/index.js'
import RestaurantCard from '../components/RestaurantCard.js'

export default {
  name: 'FavoritesView',
  components: { RestaurantCard },
  setup() {
    const list = ref([])
    const loading = ref(true)
    const error = ref('')
    onMounted(async () => {
      try {
        list.value = await restaurantApi.favorites()
      } catch (e) {
        error.value = e.message
      } finally {
        loading.value = false
      }
    })
    return { list, loading, error }
  },
  template: `
    <div class="container">
      <h1 class="page-title">Favorites</h1>
      <p class="muted">Save restaurants you love to help personalize your recommendations.</p>
      <p v-if="loading" class="muted">Loading...</p>
      <p v-else-if="error" class="error">{{ error }}</p>
      <p v-else-if="!list.length" class="muted empty">No favorites yet. Open a restaurant and select Add to Favorites.</p>
      <div v-else class="grid">
        <RestaurantCard v-for="item in list" :key="item.restaurant_id" :item="item" />
      </div>
    </div>
  `,
}
