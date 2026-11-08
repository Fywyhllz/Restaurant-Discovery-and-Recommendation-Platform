import { RouterLink } from 'vue-router'

const typeLabel = {
  fine_dining: 'Fine Dining',
  cafe: 'Cafe',
  fast_food: 'Fast Food',
  general: 'Restaurant',
}

const typeIcon = {
  fine_dining: new URL('../assets/fine-dining.svg', import.meta.url).href,
  cafe: new URL('../assets/cafe.svg', import.meta.url).href,
  fast_food: new URL('../assets/fast-food.svg', import.meta.url).href,
  general: new URL('../assets/utensils.svg', import.meta.url).href,
}

export default {
  name: 'RestaurantCard',
  components: { RouterLink },
  props: { item: { type: Object, required: true } },
  setup() {
    return { typeLabel, typeIcon }
  },
  template: `
    <RouterLink :to="\`/restaurant/\${item.restaurant_id}\`" class="card resto-card">
      <div class="top">
        <span class="chip restaurant-type"><img :src="typeIcon[item.restaurant_type] || typeIcon.general" class="restaurant-type-icon type-line-icon" alt="" />{{ typeLabel[item.restaurant_type] || 'Restaurant' }}</span>
        <span v-if="item.avg_spend_per_person != null" class="price" title="Average user-reported spending per person">HK$ {{ Number(item.avg_spend_per_person).toFixed(0) }} / person</span>
        <span v-else-if="item.price_level" class="price">{{ item.price_level }}</span>
      </div>
      <h3>{{ item.restaurant_name }}</h3>
      <p class="muted">{{ item.district }} · {{ item.address }}</p>
      <div class="meta">
        <span>★ {{ item.avg_rating == null ? 'Not rated' : Number(item.avg_rating).toFixed(1) }}</span>
        <span>{{ item.review_count || 0 }} reviews</span>
        <span>{{ item.favorite_count || 0 }} favorites</span>
      </div>
      <div class="tags">
        <span v-for="c in (item.cuisines || []).slice(0, 3)" :key="c" class="chip">{{ c }}</span>
      </div>
      <p v-if="item.recommend_reason" class="reason">{{ item.recommend_reason }}</p>
    </RouterLink>
  `,
}
