import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { restaurantApi } from '../api/index.js'
import { useUserStore } from '../stores/user.js'
import { formatReviewTime } from '../utils/date.js'

const typeLabel = {
  fine_dining: 'Fine Dining',
  cafe: 'Cafe',
  fast_food: 'Fast Food',
  general: 'Restaurant',
}

export default {
  name: 'DetailView',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const goBack = () => {
      if (window.history.state?.back) router.back()
      else router.replace({ name: 'search' })
    }
    const store = useUserStore()
    const detail = ref(null)
    const loading = ref(true)
    const error = ref('')
    const message = ref('')
    const form = reactive({ rating: 5, comment: '', spend_per_person: '', recommended_dishes: '' })

    const typeExtraText = computed(() => {
      if (!detail.value) return []
      const t = detail.value.restaurant_type
      const d = detail.value.type_details || {}
      if (t === 'fine_dining') return [`View: ${d.dining_view || '—'}`, `Reservation required: ${d.has_appointment == null ? 'Unknown' : d.has_appointment ? 'Yes' : 'No'}`]
      if (t === 'cafe') return [`WiFi: ${d.has_wifi == null ? 'Unknown' : d.has_wifi ? 'Yes' : 'No'}`, `Pet friendly: ${d.pet_friendly == null ? 'Unknown' : d.pet_friendly ? 'Yes' : 'No'}`]
      if (t === 'fast_food') return [`Preparation time: ${d.prep_time || '—'} min`, `Self-service: ${d.self_service == null ? 'Unknown' : d.self_service ? 'Yes' : 'No'}`]
      return []
    })

    const load = async () => {
      loading.value = true
      error.value = ''
      try {
        detail.value = await restaurantApi.detail(route.params.id)
      } catch (e) {
        error.value = e.message
      } finally {
        loading.value = false
      }
    }

    const toggleFavorite = async () => {
      if (!store.isLoggedIn) {
        router.push({ name: 'login', query: { redirect: route.fullPath } })
        return
      }
      try {
        if (detail.value.is_favorite) {
          await restaurantApi.removeFavorite(detail.value.restaurant_id)
          detail.value.is_favorite = false
          detail.value.favorite_count = Math.max(0, (detail.value.favorite_count || 1) - 1)
          message.value = 'Removed from favorites'
        } else {
          await restaurantApi.addFavorite(detail.value.restaurant_id)
          detail.value.is_favorite = true
          detail.value.favorite_count = (detail.value.favorite_count || 0) + 1
          message.value = 'Added to favorites. Your preferences have been updated.'
        }
      } catch (e) {
        message.value = e.message
      }
    }

    const submitReview = async () => {
      if (!store.isLoggedIn) {
        router.push({ name: 'login', query: { redirect: route.fullPath } })
        return
      }
      try {
        await restaurantApi.review(detail.value.restaurant_id, {
          ...form,
          spend_per_person: form.spend_per_person === '' ? null : Number(form.spend_per_person),
        })
        form.comment = ''
        form.spend_per_person = ''
        form.recommended_dishes = ''
        message.value = 'Review submitted. Your preferences have been updated.'
        await load()
      } catch (e) {
        message.value = e.message
      }
    }

    onMounted(load)
    watch(() => route.params.id, load)

    return { goBack, detail, loading, error, message, form, typeLabel, typeExtraText, toggleFavorite, submitReview, formatReviewTime }
  },
  template: `
    <div class="container">
      <button class="back-btn" type="button" @click="goBack">← Back</button>
      <p v-if="loading" class="muted">Loading restaurant...</p>
      <p v-else-if="error" class="error">{{ error }}</p>
      <template v-else-if="detail">
        <section class="card hero-detail">
          <div class="chips">
            <span class="chip">{{ typeLabel[detail.restaurant_type] }}</span>
            <span v-for="c in detail.cuisines" :key="c" class="chip">{{ c }}</span>
          </div>
          <h1 class="page-title">{{ detail.restaurant_name }}</h1>
          <p class="muted">{{ detail.district }} · {{ detail.address }}</p>
          <p>{{ detail.description }}</p>
          <div class="stats">
            <span>★ {{ detail.avg_rating == null ? 'Not rated' : Number(detail.avg_rating).toFixed(1) }}</span>
            <span>{{ detail.review_count }} reviews</span>
            <span>{{ detail.favorite_count }} favorites</span>
            <span v-if="detail.avg_spend_per_person != null">HK$ {{ Number(detail.avg_spend_per_person).toFixed(0) }} / person · {{ detail.spend_report_count }} spending reports</span>
            <span v-else-if="detail.price_level">Price {{ detail.price_level }}</span>
          </div>
          <div v-if="typeExtraText.length" class="extra">
            <span v-for="t in typeExtraText" :key="t" class="chip">{{ t }}</span>
          </div>
          <div class="actions">
            <button class="btn btn-primary" @click="toggleFavorite">{{ detail.is_favorite ? 'Remove from Favorites' : 'Add to Favorites' }}</button>
          </div>
          <p v-if="message" class="tip">{{ message }}</p>
        </section>

        <section class="panel card">
          <h2>Menu</h2>
          <p v-if="!detail.menu?.length" class="muted">Menu unavailable</p>
          <div class="menu-grid">
            <div v-for="m in detail.menu" :key="m.item_id" class="menu-item">
              <div>
                <strong>{{ m.item_name }}</strong>
                <p class="muted">{{ m.category }}</p>
              </div>
              <span>HK$ {{ Number(m.price).toFixed(0) }}</span>
            </div>
          </div>
        </section>

        <section class="panel card">
          <h2>Write a Review</h2>
          <form class="review-form" @submit.prevent="submitReview">
            <label>Rating
              <select v-model.number="form.rating">
                <option v-for="n in 5" :key="n" :value="n">{{ n }} / 5</option>
              </select>
            </label>
            <label>Spending per person (HK$, optional)
              <input v-model="form.spend_per_person" type="number" min="0.01" max="100000" step="0.01" placeholder="e.g. 150" />
              <small class="muted">Enter the amount per person, not the total bill.</small>
            </label>
            <label>Recommended dishes (optional)
              <input v-model="form.recommended_dishes" maxlength="500" placeholder="e.g. Roast goose, egg tart" />
            </label>
            <textarea v-model="form.comment" rows="3" placeholder="Share your dining experience"></textarea>
            <button class="btn btn-primary" type="submit">Submit Review</button>
          </form>
        </section>

        <section class="panel card">
          <h2>Reviews</h2>
          <div v-if="!detail.reviews?.length" class="muted">No reviews yet</div>
          <article v-for="r in detail.reviews" :key="r.review_id" class="review">
            <header>
              <strong>{{ r.username }}</strong>
              <span>★ {{ r.rating }}</span>
              <span class="muted">{{ formatReviewTime(r.created_at) }}</span>
            </header>
            <p v-if="r.spend_per_person != null" class="muted">Spending per person: HK$ {{ Number(r.spend_per_person).toFixed(2) }}</p>
            <p v-if="r.recommended_dishes"><strong>Recommended dishes:</strong> {{ r.recommended_dishes }}</p>
            <p>{{ r.comment || '(No written review)' }}</p>
          </article>
        </section>
      </template>
    </div>
  `,
}
