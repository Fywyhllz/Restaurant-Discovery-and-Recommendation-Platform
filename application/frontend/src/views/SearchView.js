import { onActivated, onMounted, reactive, ref, watch } from 'vue'
import { restaurantApi } from '../api/index.js'
import RestaurantCard from '../components/RestaurantCard.js'

export default {
  name: 'SearchView',
  components: { RestaurantCard },
  setup() {
    const filters = reactive({
      keyword: '',
      cuisine_id: '',
      district: '',
      price_level: '',
      restaurant_type: '',
      sort: 'balanced',
    })
    const cuisines = ref([])
    const districts = ref([])
    const list = ref([])
    const total = ref(0)
    const loading = ref(false)
    const error = ref('')

    const search = async () => {
      loading.value = true
      error.value = ''
      try {
        const params = { ...filters, include_total: true }
        if (!params.cuisine_id) delete params.cuisine_id
        else params.cuisine_id = Number(params.cuisine_id)
        const result = await restaurantApi.list(params)
        list.value = result.items
        total.value = result.total
      } catch (e) {
        error.value = e.message
      } finally {
        loading.value = false
      }
    }

    onMounted(async () => {
      ;[cuisines.value, districts.value] = await Promise.all([
        restaurantApi.cuisines(),
        restaurantApi.districts(),
      ])
      await search()
    })

    onActivated(() => {
      // Keep filters/results, but refresh prices after returning from a review.
      if (list.value.length) search()
    })

    let timer
    watch(filters, () => {
      clearTimeout(timer)
      timer = setTimeout(search, 280)
    }, { deep: true })

    return { filters, cuisines, districts, list, total, loading, error, search }
  },
  template: `
    <div class="container">
      <h1 class="page-title">Search & Filters</h1>
      <p class="muted">Filter by cuisine, district, and restaurant type. Results balance ratings, review count, and popularity.</p>
      <form class="card filters" @submit.prevent="search">
        <input v-model="filters.keyword" placeholder="Search restaurant names, addresses, or descriptions" />
        <select v-model="filters.cuisine_id">
          <option value="">All cuisines</option>
          <option v-for="c in cuisines" :key="c.cuisine_id" :value="c.cuisine_id">{{ c.cuisine_name }}</option>
        </select>
        <select v-model="filters.district">
          <option value="">All districts</option>
          <option v-for="d in districts" :key="d" :value="d">{{ d }}</option>
        </select>
        <select v-model="filters.price_level" disabled title="Price information is not available">
          <option value="">Price unavailable</option>
          <option value="$">$</option>
          <option value="$$">$$</option>
          <option value="$$$">$$$</option>
          <option value="$$$$">$$$$</option>
        </select>
        <select v-model="filters.restaurant_type">
          <option value="">All types</option>
          <option value="fine_dining">Fine Dining</option>
          <option value="cafe">Cafe</option>
          <option value="fast_food">Fast Food</option>
          <option value="general">General Restaurant</option>
        </select>
      </form>
      <p v-if="loading" class="muted">Searching...</p>
      <p v-else-if="error" class="error">{{ error }}</p>
      <div class="search-results-toolbar">
        <p v-if="!loading && !error" class="muted result">Showing {{ list.length }} of {{ total }} restaurants</p>
        <label class="search-sort">Sort by
          <select v-model="filters.sort">
            <option value="balanced">Recommended</option>
            <option value="rating">Highest rating</option>
            <option value="reviews">Most reviews</option>
            <option value="favorites">Most favorites</option>
          </select>
        </label>
      </div>
      <div class="grid">
        <RestaurantCard v-for="item in list" :key="item.restaurant_id" :item="item" />
      </div>
    </div>
  `,
}
