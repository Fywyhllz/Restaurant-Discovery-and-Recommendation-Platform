import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'
import HomeView from '../views/HomeView.js'
import SearchView from '../views/SearchView.js'
import DetailView from '../views/DetailView.js'
import FavoritesView from '../views/FavoritesView.js'
import PreferencesView from '../views/PreferencesView.js'
import LoginView from '../views/LoginView.js'
import RegisterView from '../views/RegisterView.js'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/search', name: 'search', component: SearchView },
    { path: '/restaurant/:id', name: 'detail', component: DetailView },
    { path: '/favorites', name: 'favorites', component: FavoritesView, meta: { auth: true } },
    { path: '/preferences', name: 'preferences', component: PreferencesView, meta: { auth: true } },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
  ],
  scrollBehavior: (to, from, savedPosition) => savedPosition || { top: 0 },
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (to.meta.auth && !store.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})

export default router
