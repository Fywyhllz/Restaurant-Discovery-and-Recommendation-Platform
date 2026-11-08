import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { restaurantApi } from '../api/index.js'
import { useUserStore } from '../stores/user.js'
import RestaurantCard from '../components/RestaurantCard.js'

export default {
  name: 'HomeView',
  components: { RouterLink, RestaurantCard },
  setup() {
    const store = useUserStore()
    const list = ref([])
    const loading = ref(true)
    const error = ref('')
    onMounted(async () => {
      try {
        list.value = await restaurantApi.recommendations({ limit: 12 })
      } catch (e) {
        error.value = e.message
      } finally {
        loading.value = false
      }
    })
    return { store, list, loading, error }
  },
  template: `
    <div class="container">
      <section class="hero card">
        <div class="hero-copy">
          <p class="eyebrow">Restaurant Discovery & Recommendation</p>
          <h1 class="page-title">Find your next favorite restaurant</h1>
          <p class="muted lead">
            Discover Hong Kong restaurants, explore reviews, and save your favorites for recommendations tailored to your taste.
          </p>
          <div class="hero-actions">
            <RouterLink class="btn btn-primary" to="/search">Explore Restaurants</RouterLink>
            <RouterLink v-if="store.isLoggedIn && store.isNewUser" class="btn btn-ghost" to="/preferences">Set Cuisine Preferences</RouterLink>
            <RouterLink v-else-if="!store.isLoggedIn" class="btn btn-ghost" to="/register">Create an Account</RouterLink>
          </div>
        </div>
        <div class="hero-panel" aria-hidden="true">
          <div class="orb"></div>
          <div class="plate"><span>CN</span><span>JP</span><span>TH</span><span>KR</span></div>
        </div>
      </section>

      <section class="section">
        <div class="section-head">
          <h2 class="page-title" style="font-size:1.7rem">{{ store.isLoggedIn ? 'Recommended for You' : 'Popular Restaurants' }}</h2>
          <p class="muted">{{ store.isLoggedIn ? 'Selected using your cuisine preferences, ratings, reviews, and favorites.' : 'Explore popular restaurants. Sign in for personalized recommendations.' }}</p>
        </div>
        <p v-if="loading" class="muted">Loading recommendations...</p>
        <p v-else-if="error" class="error">{{ error }}</p>
        <div v-else class="grid">
          <RestaurantCard v-for="item in list" :key="item.restaurant_id" :item="item" />
        </div>
      </section>
    </div>
  `,
}
