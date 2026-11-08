import { KeepAlive } from 'vue'
import { RouterView } from 'vue-router'
import AppHeader from './components/AppHeader.js'
import { useBackToTop } from './composables/useBackToTop.js'

export default {
  name: 'App',
  components: { AppHeader, RouterView, KeepAlive },
  setup() {
    return useBackToTop()
  },
  template: `
    <div class="app-shell">
      <AppHeader />
      <main class="main">
        <RouterView v-slot="{ Component }">
          <KeepAlive include="SearchView">
            <component :is="Component" />
          </KeepAlive>
        </RouterView>
      </main>
      <button v-if="showBackToTop" class="back-to-top" type="button"
        aria-label="Back to top" title="Back to top" @click="backToTop">
        <span class="back-to-top-arrow" aria-hidden="true">↑</span>
        <span>Back to top</span>
      </button>
      <footer class="footer">
        <div class="container">DineSmart · Restaurant Discovery & Personalized Recommendations · CS5003</div>
      </footer>
    </div>
  `,
}
