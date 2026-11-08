import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

export default {
  name: 'AppHeader',
  components: { RouterLink },
  setup() {
    const store = useUserStore()
    const route = useRoute()
    const router = useRouter()
    const logout = () => {
      store.logout()
      router.push('/')
    }
    return { store, route, logout }
  },
  template: `
    <header class="header">
      <div class="container nav">
        <RouterLink to="/" class="brand">
          <span class="brand-mark">D</span>
          <span class="brand-text">
            <strong>DineSmart</strong>
            <small>Restaurant Discovery</small>
          </span>
        </RouterLink>
        <nav class="links">
          <RouterLink to="/" :class="{ active: route.name === 'home' }">Recommendations</RouterLink>
          <RouterLink to="/search" :class="{ active: route.name === 'search' }">Search & Filters</RouterLink>
          <RouterLink v-if="store.isLoggedIn" to="/favorites" :class="{ active: route.name === 'favorites' }">Favorites</RouterLink>
          <RouterLink v-if="store.isLoggedIn" to="/preferences" :class="{ active: route.name === 'preferences' }">Cuisine Preferences</RouterLink>
        </nav>
        <div class="actions">
          <template v-if="store.isLoggedIn">
            <span class="welcome">Hello, {{ store.user && store.user.username }}</span>
            <button class="btn btn-ghost" @click="logout">Sign out</button>
          </template>
          <template v-else>
            <RouterLink class="btn btn-ghost" to="/login">Sign in</RouterLink>
            <RouterLink class="btn btn-primary" to="/register">Register</RouterLink>
          </template>
        </div>
      </div>
    </header>
  `,
}
